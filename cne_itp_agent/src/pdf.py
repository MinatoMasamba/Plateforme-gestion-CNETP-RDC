# -*- coding: utf-8 -*-
"""Generation des PDF institutionnels (bleu marine / blanc) avec reportlab."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from . import config
from .data import TOITRES

NAVY = colors.HexColor("#1f3864")
NAVY_LIGHT = colors.HexColor("#3a5a97")
GRIS = colors.HexColor("#eef1f6")
GRIS_CLAIR = colors.HexColor("#f7f9fc")

S = getSampleStyleSheet()
T_TITRE = ParagraphStyle("ocene_titre", parent=S["Title"], textColor=NAVY, fontSize=16)
ST = ParagraphStyle("ocene_st", parent=S["Heading2"], textColor=NAVY, fontSize=12.5,
                    spaceBefore=10, spaceAfter=4)
TXT = ParagraphStyle("ocene_txt", parent=S["BodyText"], fontSize=10.3, leading=14)
CASE = ParagraphStyle("ocene_case", parent=S["BodyText"], fontSize=9.2, leading=12.5)
PIED = ParagraphStyle("ocene_pied", parent=S["BodyText"], fontSize=7.8, textColor=colors.HexColor("#555f6e"))


def _t_entete_style():
    return [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c3cbd8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRIS_CLAIR]),
        ("FONTSIZE", (0, 0), (-1, -1), 8.6),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]


def nouveau_doc(nom_pdf, titre, auteur="CNE-ITP — agent de suivi"):
    return SimpleDocTemplate(
        str(config.PDF_DIR / nom_pdf), pagesize=A4,
        title=titre, author=auteur,
        topMargin=18 * mm, bottomMargin=18 * mm,
    )


def _pied_canvas(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7.6)
    c.setFillColor(colors.HexColor("#666f7e"))
    c.drawString(18 * mm, 10 * mm,
                 "CNE-ITP — Agent de suivi des experts | données arrêtées au " + config.TIMESTAMP_SOURCE)
    c.drawRightString(192 * mm, 10 * mm, "Page %d" % doc.page)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.line(18 * mm, 13.5 * mm, 192 * mm, 13.5 * mm)
    c.restoreState()


def TableauSimple(donnees, largeurs=None):
    t = Table(donnees, colWidths=largeurs, repeatRows=1)
    t.setStyle(TableStyle(_t_entete_style()))
    return t


def graphique_par_tome(titres_valeurs, titre="Répartition"):
    dt = Drawing(430, 200)
    bc = VerticalBarChart()
    bc.x = 50
    bc.y = 40
    bc.height = 130
    bc.width = 350
    bc.fillColor = GRIS
    bc.bars[0].fillColor = NAVY
    n = max((v for _, v in titres_valeurs), default=0) or 1
    bc.valueAxis.valueMin = 0
    bc.valueAxis.valueMax = n + 2
    bc.categoryAxis.categoryNames = ["T%s" % t for t, _ in titres_valeurs]
    bc.data = [[v for _, v in titres_valeurs]]
    bc.strokeColor = colors.white
    dt.add(bc)
    for i, (_, v) in enumerate(titres_valeurs):
        x = bc.x + bc.width * (i + 0.5) / len(titres_valeurs)
        dt.add(String(x, bc.y + bc.height + 6, str(v), textAnchor="middle",
                      fontName="Helvetica-Bold", fontSize=8, fillColor=NAVY))
    return dt


# ----------------------------------------------------------------- 1) bilan général
def bilan_general_pdf(totaux, par_tome, nomines_sans_compte=0):
    nom = "01_bilan_general_hebdomadaire.pdf"
    doc = nouveau_doc(nom, "Bilan général hebdomadaire — plateforme CNE-ITP")
    elems = [
        Paragraph("Bilan général hebdomadaire", T_TITRE),
        Paragraph("Plateforme numérique de la CNE-ITP — Rapport pour validation du responsable", TXT),
        Spacer(1, 6),
    ]
    tot = [
        ["Indicateur", "Valeur", "Précision"],
        ["Experts enregistrés (hors administration)", str(totaux["total_experts"]),
         "copie de la base excluant les superadministrateurs"],
        ["Adresses e-mail distinctes saisies", str(totaux["adresses_uniques"]), "aucune adresse confirmée dans la copie"],
        ["Experts ayant accédé à la plateforme", str(totaux["connectes"]), "au moins une connexion consignée"],
        ["Experts jamais connectés", str(totaux["jamais_connectes"]), "aucune connexion consignée"],
        ["Profils complets", str(totaux["profils_complets"]), "état au " + config.TIMESTAMP_SOURCE],
        ["Profils incomplets", str(totaux["profils_incomplets"]), "CV et/ou spécialité à compléter"],
        ["Nouveaux experts depuis le 22/10", str(totaux["nouveaux_depuis_22_10"]), "comptes récents"],
        ["Sessions suivies (cumul)", str(totaux["sessions_total"]), "📘_SESSIONS"],
        ["Temps d'activité suivi (cumul)", "%.2f min (~%.2f h)" % (totaux["minutes_suivies"], totaux["minutes_suivies"] / 60.0),
         "mesure consignée ; ne constitue pas un temps de fréquentation global"],
        ["Nominations annexe 2 sans compte", str(nomines_sans_compte),
         "présentes dans le communiqué, absentes de la base"],
    ]
    elems.append(TableauSimple(tot, [82 * mm, 28 * mm, 64 * mm]))
    elems.append(Spacer(1, 10))
    elems.append(Paragraph("Experts par tome (base et nominations officielles)", ST))
    vals = [(t, len(par_tome[t]["presentes_deux_sources"]) + len(par_tome[t]["en_base_absents_communiques"])
             + len(par_tome[t]["nomines_absents_base"])) for t in sorted(par_tome) if t != "ST"]
    elems.append(graphique_par_tome(vals))
    elems.append(Spacer(1, 6))
    lignes = [["Tome", "Code", "Sous-commission", "En base", "Nommés absents de la base"]]
    for t in sorted(par_tome):
        if t == "ST":
            continue
        info = par_tome[t]
        noms_base = len(info["presentes_deux_sources"]) + len(info["en_base_absents_communiques"])
        lignes.append([str(t), info["code"], Paragraph(info["nom"], CASE), str(noms_base),
                       str(len(info["nomines_absents_base"]))])
    elems.append(TableauSimple(lignes, [12 * mm, 22 * mm, 84 * mm, 24 * mm, 32 * mm]))
    elems.append(Spacer(1, 8))
    elems.append(Paragraph(
        "Note méthodologique : chaque chiffre est issu de la copie de la base arrêtée au " +
        config.TIMESTAMP_SOURCE + ". Le seuil des 60 heures de fréquentation cumulée est un objectif de "
        "mobilisation annoncé par le responsable : il ne résulte pas d'une mesure confirmée par les journaux "
        "de la copie (temps suivi cumulé : ~%.2f h)." % (totaux["minutes_suivies"] / 60.0), TXT))
    doc.build(elems, onFirstPage=_pied_canvas, onLaterPages=_pied_canvas)
    return nom


def par_tome_t0():
    return {}


# ------------------------------------------------------------------ 2) rapport presidentiel
def rapport_president_pdf(info):
    nom = "rapport_t%d_%s.pdf" % (info["tome"], info["code"].lower())
    doc = nouveau_doc(nom, "Rapport confidentiel — %s" % info["nom"])
    elems = [
        Paragraph("Rapport confidentiel", T_TITRE),
        Paragraph(
            "Commission nationale d'élaboration des normes ITP<br/>Sous-commission : %s — Tome %d (%s)"
            % (info["nom"], info["tome"], info["code"]), TXT),
        Paragraph("Président enregistré : %s | Email utilisable : %s | Statut adresse : %s"
                  % (info["president_nom"] or "non établi", info["president_email"] or "aucune — ANOMALIE À TRAITER",
                     info["president_statut"]), TXT),
        Spacer(1, 6),
        Paragraph("Rapport destiné exclusivement au président de la sous-commission. " +
                  "État de la base : " + config.TIMESTAMP_SOURCE + ".", TXT),
        Spacer(1, 6),
    ]
    cult = [
        ["Indicateur", "Valeur"],
        ["Experts officiellement répertoriés",
         str(len(info["presentes_deux_sources"]) + len(info["en_base_absents_communiques"]) +
             len(info["nomines_absents_base"]))],
        ["Experts enregistrés dans la plateforme",
         str(len(info["presentes_deux_sources"]) + len(info["en_base_absents_communiques"]))],
        ["Experts présents dans les deux sources", str(len(info["presentes_deux_sources"]))],
        ["Experts uniquement dans les communiqués", str(len(info["nomines_absents_base"]))],
        ["Experts uniquement dans la base", str(len(info["en_base_absents_communiques"]))],
        ["Experts jamais connectés", str(len(info["jamais_connectes"]))],
        ["Experts avec profil incomplet", str(len(info["profil_incomplet"]))],
        ["Experts actifs", str(len(info["actifs"]))],
        ["Temps d'activité cumulé (suivi)", "%.2f min (~%.2f h)" % (info["minutes"], info["minutes"] / 60.0)],
    ]
    elems.append(TableauSimple(cult, [92 * mm, 82 * mm]))
    elems.append(Spacer(1, 8))

    def bloc(titre, lignes):
        elems.append(Paragraph(titre, ST))
        if lignes:
            t = Table([[Paragraph(x, CASE)] for x in lignes], colWidths=[178 * mm])
            t.setStyle(TableStyle(_t_entete_style()))
            elems.append(t)
        else:
            elems.append(Paragraph("Aucun cas à relever.", TXT))

    lst = bloc
    elems.append(Paragraph("Listes nominatives", ST))
    elems.append(Spacer(1, 3))

    lst("A. Experts nommés, mais absents de la base", [
        "%s — référence : communiqué n°003, annexe 2, page %s | identifiant possible : %s"
        % (n["nom_officiel"], n["page_communique"], ", ".join(n["ids_apparies"]) or "—")
        for n in info["nomines_absents_base"]])
    lst("B. Experts présents dans la base, mais absents des communiqués", [
        "%s (id %s) — rattachement plateforme : %s | contexte : %s — vérification administrative"
        % (r["expert"]["nom_complet"], r["expert"]["id"],
           "/".join(r["expert"]["codes_base"]) or "—",
           r["expert"]["situation_rapprochement"] or "—")
        for r in info["en_base_absents_communiques"]])
    lst("C. Experts n'ayant jamais enregistré de connexion", [
        "%s (id %s) — statut : %s | compte créé : %s"
        % (r["expert"]["nom_complet"], r["expert"]["id"],
           r["expert"]["profil_etat_estime_au_02_11"], r["expert"]["cree_le"][:10] or "—")
        for r in info["jamais_connectes"]])
    missing_notes = []
    for r in info["profil_incomplet"]:
        e = r["expert"]
        manq = []
        if e["cv_depose"].lower() != "oui":
            manq.append("CV absent")
        if e["specialites_renseignees"].lower() != "oui":
            manq.append("domaine de compétence absent")
        if not e["connecte"]:
            manq.append("profil vide (jamais connecté)")
        missing_notes.append("%s (id %s) — manquants : %s"
                             % (e["nom_complet"], e["id"], ", ".join(manq) or "inconnu"))
    lst("D. Experts ayant un profil incomplet", missing_notes)
    lst("E. Experts actifs", [
        "%s (id %s) — sessions : %d | minutes suivies : %.2f | dernière connexion : %s"
        % (r["expert"]["nom_complet"], r["expert"]["id"], r["expert"]["sessions"], r["expert"]["minutes"],
           r["expert"]["derniere_connexion"][:10] or "—")
        for r in info["actifs"]])
    lst("F. Correspondances incertaines", [
        "%s (id %s) — %s | rattachement : %s"
        % (r["expert"]["nom_complet"], r["expert"]["id"],
           r["motif_anomalie"] or r["expert"]["situation_rapprochement"] or "à vérifier",
           "/".join(r["expert"]["codes_annexe2"] or r["expert"]["codes_base"] or ["—"]))
        for r in info["rattachement_incertain"]])
    elems.append(Spacer(1, 6))
    elems.append(Paragraph(
        "Nous vous invitons à prendre les dispositions utiles pour sensibiliser les membres concernés et "
        "faciliter leur participation aux travaux déjà engagés au sein de votre sous-commission.", TXT))
    elems.append(Spacer(1, 4))
    elems.append(Paragraph(
        "Message automatique généré le %s — coordination CNE-ITP. Ce document ne doit pas être diffusé "
        "au-delà du bureau de votre sous-commission." % config.DATE_GENERATION, PIED))
    doc.build(elems, onFirstPage=_pied_canvas, onLaterPages=_pied_canvas)
    return nom


# ------------------------------------------------------------------ 3) ecarts
def rapports_ecarts_pdf(bundle, par_tome):
    nom = "03_rapports_ecarts_base_nominations.pdf"
    doc = nouveau_doc(nom, "Rapport des écarts base / nominations")
    elems = [
        Paragraph("Rapport des écarts entre la base et les nominations officielles", T_TITRE),
        Paragraph("Constat au %s — source : copie de base et communiqué n°003 (annexes 1 et 2)."
                  % config.TIMESTAMP_SOURCE, TXT),
        Spacer(1, 6),
    ]
    sans_compte = [n for n in bundle["nominations"] if n["sans_compte"]]
    elems.append(Paragraph("1. Nominations sans compte identifié (%d)" % len(sans_compte), ST))
    if sans_compte:
        rows = [[Paragraph("<b>%s</b>" % n["nom_officiel"], CASE), n["sous_commission_annexe"],
                 "page %s" % n["page_communique"]] for n in sans_compte]
        t = Table([[Paragraph("<b>Nom</b>", CASE), Paragraph("<b>Sous-commission</b>", CASE),
                    Paragraph("<b>Page</b>", CASE)]] + rows, colWidths=[84 * mm, 40 * mm, 54 * mm])
        t.setStyle(TableStyle(_t_entete_style()))
        elems.append(t)
    elems.append(Spacer(1, 8))
    amb = [n for n in bundle["nominations"] if n["ambigu"]]
    elems.append(Paragraph("2. Appariements ambigus : plusieurs comptes possibles (%d)" % len(amb), ST))
    if amb:
        rows = [[Paragraph("<b>%s</b> — ids possibles : %s" % (n["nom_officiel"], ", ".join(n["ids_apparies"]) or "—"),
                           CASE), n["sous_commission_annexe"]] for n in amb]
        t = Table([[Paragraph("<b>Nomination</b>", CASE), Paragraph("<b>Code</b>", CASE)]] + rows,
                  colWidths=[130 * mm, 48 * mm])
        t.setStyle(TableStyle(_t_entete_style()))
        elems.append(t)
    elems.append(Spacer(1, 8))
    double_email = bundle["emails_partages"]
    elems.append(Paragraph("3. Adresses e-mail partagées par plusieurs comptes (%d)" % len(double_email), ST))
    if double_email:
        rows = [[mail, ", ".join(ids)] for mail, ids in double_email.items()]
        t = Table([[Paragraph("<b>Adresse</b>", CASE), Paragraph("<b>Identifiants</b>", CASE)]] + rows,
                  colWidths=[110 * mm, 68 * mm])
        t.setStyle(TableStyle(_t_entete_style()))
        elems.append(t)
    elems.append(Spacer(1, 8))
    doublons_nom = bundle["doublons_nom"]
    elems.append(Paragraph("4. Homonymies probables (noms normalisés identiques) : %d" % len(doublons_nom), ST))
    if doublons_nom:
        elems.append(Paragraph(", ".join("%s → %s" % (n, "/".join(ids)) for n, ids in doublons_nom.items()), TXT))
    elems.append(Spacer(1, 8))
    anomalies = [a for a in bundle["anomalies"] if a["origine"] == "Base"]
    elems.append(Paragraph("5. Anomalies d'adresse à contrôler avant diffusion (%d fiches base)" % len(anomalies), ST))
    shared = [a for a in anomalies if "adresse" in a["motif"] or "domaine" in a["motif"]]
    if shared:
        rows = [[a["identifiant"], a["nom"], a["email"], a["motif"]] for a in shared]
        t = Table([[Paragraph("<b>Id</b>", CASE), Paragraph("<b>Nom</b>", CASE),
                    Paragraph("<b>Email</b>", CASE), Paragraph("<b>Motif</b>", CASE)]] + rows,
                  colWidths=[12 * mm, 52 * mm, 62 * mm, 52 * mm])
        t.setStyle(TableStyle(_t_entete_style()))
        elems.append(t)
    elems.append(Spacer(1, 8))
    elems.append(Paragraph(
        "6. Présidences sans président établi ni adresse : SC-GF (Tome 2) et SC-ETR (Tome 4). "
        "Ne pas deviner d'adresse ; traiter via le secrétariat technique.", TXT))
    elems.append(Paragraph(
        "7. Adresses suspectes signalées : rempuru@yaoo.fr (domaine probablement erroné), eded@gmail.com "
        "(nom « MASAMBA . » vraisemblablement de test) — à confrmer avant diffussion personnalisée.", TXT))
    doc.build(elems, onFirstPage=_pied_canvas, onLaterPages=_pied_canvas)
    return nom


# ------------------------------------------------------------------ 4) apercu messages
def apercu_messages_pdf(exemples_relance):
    """PDF de relecture : bilan complet + un exemple par cas de relance.

    exemples_relance : liste de dicts {"cas": str, "expert": dict}
    """
    from . import gabarits
    import re
    nom = "04_apercu_bilans_relances.pdf"
    doc = nouveau_doc(nom, "Aperçu des messages — bilan et relances")
    elems = [
        Paragraph("Aperçu des messages de communication", T_TITRE),
        Paragraph("Sujet : " + gabarits.BILAN_OBJET + " — message commun à tous les experts avec e-mail utilisé.", TXT),
        Spacer(1, 4),
    ]
    htm = gabarits.bilan()
    simple = re.sub(r"<(style|head)[\s\S]*?</\1>", "", htm, flags=re.S)
    simple = re.sub(r"<div class='pied'>.*?</div>", "", simple, flags=re.S)
    simple = simple.replace("<div class='bandeau'>", "").replace("</div>", "")
    simple = simple.replace("<body>", "").replace("</body>", "").replace("<html>", "").replace("</html>", "")
    elems.extend(paragraphes_message(simple))
    elems.append(Spacer(1, 10))
    groupes = {}
    for ex in exemples_relance:
        groupes.setdefault(ex["cas"], []).append(ex)
    for cas in sorted(groupes):
        ex = groupes[cas][0]
        total = len(groupes[cas])
        elems.append(Paragraph(
            "Cas %s — %s | exemple : %s (%s) | total %d message(s)"
            % (cas, gabarits.RELANCE_OBJETS[cas].split("|")[1].strip(),
               ex["expert"]["nom_complet"], ex["expert"]["email"], total), ST))
        elems.extend(paragraphes_message(gabarits.relance(cas, ex["expert"])))
        elems.append(Spacer(1, 8))
    doc.build(elems, onFirstPage=_pied_canvas, onLaterPages=_pied_canvas)
    return nom


def paragraphes_message(htm):
    import re
    from reportlab.platypus import Paragraph
    from reportlab.platypus.paragraph import Paragraph as _P  # noqa
    st = ParagraphStyle("ocene_msg", parent=TXT, fontSize=9.3, leading=13)
    mcorps = re.search(r"<div class='corps'>([\s\S]*?)<div class='pied'>", htm)
    corps = mcorps.group(1) if mcorps else htm
    corps = re.sub(r"<(style|head)[\s\S]*?</\1>", "", corps, flags=re.S)
    corps = corps.replace("<ul>", "").replace("</ul>", "")
    morceaux = re.split(r"(?=<(?:p|li|h3|div)\b)", corps)
    rendus = []
    est_titre = False
    for morceau in morceaux:
        est_titre = morceau.strip().startswith("<h3")
        est_puce = morceau.strip().startswith("<li")
        texte = re.sub(r"</?\s*(?:p|li|h3|div|ul|span|body|html)[^>]*>", "", morceau)
        texte = re.sub(r"\s*<br\s*/?\s*>(.*)$", "", texte)
        texte = re.sub(r"(?i)</?a[^>]*>", "", texte)
        texte = texte.replace("<b>", "").replace("</b>", "").replace("<em>", "").replace("</em>", "")
        texte = texte.strip()
        if not texte or texte.startswith("<"):
            continue
        if est_puce:
            texte = "• " + texte
        if texte.endswith("<") or texte.startswith("br"):
            texte = texte.lstrip("b r")
        rendus.append(Paragraph(str(texte), st))
    return rendus
