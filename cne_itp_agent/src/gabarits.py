# -*- coding: utf-8 -*-
"""Gabarits institutionnels : bilan hebdomadaire, relances A-D, rapport presidentiel."""
import html

from . import config
from .data import TOITRES

BLEU = "#1f3864"
GRIS = "#f2f4f8"

BILAN_OBJET = "CNE-ITP | Bilan hebdomadaire et poursuite des activités"
RELANCE_OBJETS = {
    "A": "CNE-ITP | Votre compte d'expert est prêt — connectez-vous",
    "B": "CNE-ITP | Votre profil d'expert est à compléter (CV, spécialité)",
    "C": "CNE-ITP | Vérifiez votre rattachement de sous-commission",
    "D": "CNE-ITP | Reprise des travaux de votre sous-commission",
}
RAPPORT_OBJET = "CNE-ITP | Situation hebdomadaire des experts de votre sous-commission"

MAJ_OBJET = "CNE-ITP | Action requise — Mise à jour obligatoire de votre profil expert"
PAGE_MAJ = "https://workalldomain.pythonanywhere.com/mise-a-jour-profil/"

_ETAPES_MAJ_TXT = (
    "\n1. Connectez-vous : {site}\n"
    "2. Sans acces enregistré : option « Mot de passe oublié », un code de récupération vous sera envoyé par e-mail.\n"
    "3. Actualisez vos informations personnelles et professionnelles, puis joignez votre CV actualisé au format PDF.\n"
    "4. Précisez vos domaines de compétence, puis confirmez ou modifiez votre sous-commission et votre groupe de travail.\n"
    "5. Validez le formulaire pour enregistrer votre mise à jour.\n"
)

_HTML_MAJ_HTM = (
    "<p class='maj-titre'>Mise à jour obligatoire du profil et de l'affectation</p>"
    "<p>Conformément au communiqué officiel publié sur la plateforme, tous les experts doivent procéder à la "
    "<strong>mise à jour obligatoire de leur profil et de leur affectation</strong> :</p>"
    "<ol class='maj'>"
    "<li><strong>Connectez-vous</strong> : {page}</li>"
    "<li>Sans accès enregistré : option <strong>« Mot de passe oublié »</strong> — un code de récupération vous sera envoyé par e-mail ;</li>"
    "<li><strong>Actualisez</strong> vos informations personnelles et professionnelles, puis <strong>joignez votre CV actualisé au format PDF</strong> ;</li>"
    "<li><strong>Précisez vos domaines de compétence</strong>, puis <strong>confirmez ou modifiez votre sous-commission</strong> et votre groupe de travail ;</li>"
    "<li><strong>Validez le formulaire</strong> pour enregistrer votre mise à jour.</li>"
    "</ol>"
    "<p class='note'>Les anciens groupes de travail sont conservés : vous pouvez maintenir votre affectation actuelle ou en "
    "demander une nouvelle, conformément à la nouvelle structure. La mise à jour demeure <strong>obligatoire même si vous "
    "souhaitez conserver votre groupe actuel</strong>. Sans régularisation, l'accès à la plateforme et la participation aux "
    "activités peuvent être suspendus jusqu'à régularisation, conformément aux décisions des responsables habilités.</p>"
    "<p>Prière d'effectuer cette opération <strong>dans les plus brefs délais</strong>. La coordination compte sur votre "
    "diligence pour le bon démarrage des travaux.</p>"
)

_TXT_MAJ_TXT = (
    "\nMISE A JOUR OBLIGATOIRE DU PROFIL ET DE L'AFFECTATION\n"
    "Conformément au communiqué officiel publié sur la plateforme, tous les experts doivent procéder à la mise a jour obligatoire de leur profil et de leur affectation.\n"
    + _ETAPES_MAJ_TXT +
    "\nAnciens groupes conservés : vous pouvez maintenir votre affectation actuelle ou en demander une nouvelle, conformément à la nouvelle structure. "
    "La mise a jour demeure obligatoire même si vous souhaitez conserver votre groupe actuel. Sans régularisation, l'accès à la plateforme et la participation "
    "aux activités peuvent être suspendus jusqu'à régularisation.\n"
    "Prière d'effectuer cette opération dans les plus brefs délais. La coordination compte sur votre diligence pour le bon démarrage des travaux.\n"
)


def _ech(t):
    return html.escape(str(t), quote=False)


def _css():
    return (
        "body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.55}"
        ".bandeau{background:%(b)s;color:#fff;padding:14px 20px;text-align:center}"
        ".bandeau h2{margin:0;font-size:18px}"
        ".corps{padding:16px 20px}"
        "table{border-collapse:collapse;width:100%%;margin:10px 0;font-size:13px}"        "th{background:%(b)s;color:#fff;padding:6px 10px;text-align:left}"
        "td{border:1px solid #c9cfd8;padding:6px 10px}"
        "tr:nth-child(even){background:%(g)s}"
        "h3{color:%(b)s;border-bottom:2px solid %(b)s;padding-bottom:3px;font-size:15px}"
        "ul{margin:4px 0 12px 18px;padding:0}li{margin:2px 0}"
        "ol.maj{margin:4px 0 12px 18px;padding:0}ol.maj li{margin:3px 0}"
        ".maj-titre{background:%(g)s;border-left:4px solid %(b)s;padding:8px 12px;font-weight:bold;color:%(b)s}"
        ".note{background:%(g)s;padding:8px 12px;font-size:13px}"
        ".pied{background:%(g)s;padding:10px 20px;font-size:11px;color:#555}"
        ".sig{margin-top:18px}"
    ) % {"b": BLEU, "g": GRIS}


def _page(titre, corps, pied_note=""):
    return (
        "<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><title>{t}</title>"
        "<style>{css}</style></head><body>"
        "<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>"
        "<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>"
        "<div class='corps'>{c}</div>"
        "<div class='pied'>{p}<br>Généré le {d} — message institutionnel automatique</div>"
        "</body></html>"
    ).format(css=_css(), c=corps,
             t=_ech(titre),
             p=_ech(pied_note or "Message automatique — ne pas répondre directement."),
             d=config.DATE_GENERATION)


def _rattachement(exp):
    code = ""
    if exp["codes_annexe2"]:
        code = exp["codes_annexe2"][0]
    elif exp["codes_base"]:
        code = exp["codes_base"][0]
    for t, (code_t, nom_t) in TOITRES.items():
        if code and code == code_t.replace("SC-", ""):
            return "Tome %d — %s" % (t, nom_t)
    return "rattachement à préciser"


# ----------------------------------------------------------------------------- bilan
def bilan() -> str:
    corps = (
        "<p>Bonjour chers collègues,</p>"
        "<p>Nous sommes vendredi, et cette semaine d'activités arrive à son terme.</p>"
        "<p>La plateforme numérique de la Commission nationale d'élaboration des normes ITP poursuit son "
        "fonctionnement, avec la participation progressive des experts de nos différentes sous-commissions.</p>"
        "<p>Nous poursuivons notre mobilisation avec l'objectif de franchir le cap des "
        "<b>60 heures de participation cumulée</b> : chaque connexion et chaque contribution font avancer "
        "cet élan collectif.</p>"
        "<ul>"
        "<li>Certaines sous-commissions ont commencé leurs travaux ; la participation de chacun reste "
        "nécessaire.</li>"
        "<li>Consulter les informations de votre sous-commission : "
        "<a href='{}' style=\"color:{}\">{}</a></li>".format(config.SITE_URL, BLEU, config.SITE_URL) +
        "<li>Si votre profil est incomplet (CV, domaine de compétence), prenez quelques instants pour le "
        "compléter.</li>"
        "<li>Poursuivez vos contributions : documents des normes, corrections, avis techniques.</li>"
        "</ul>"
        "<p>Indicateur de mobilisation : un état plus récent des connexions sera communiqué lors du prochain "
        "bilan. Les chiffres du présent message portent sur la base arrêtée au {}.</p>".format(config.TIMESTAMP_SOURCE) +
        "<p>Bon travail à toutes et à tous ; chaque participation compte.</p>"
        "<p class='sig'>La coordination CNE-ITP</p>"
    )
    return _page("Bilan hebdomadaire", corps)


def bilan_texte() -> str:
    return (
        "Bonjour chers collègues,\n\n"
        "Nous sommes vendredi, et cette semaine d'activités arrive à son terme.\n\n"
        "La plateforme numérique de la Commission nationale d'élaboration des normes ITP poursuit son "
        "fonctionnement, avec la participation progressive des experts de nos différentes sous-commissions.\n\n"
        "Nous poursuivons notre mobilisation avec l'objectif de franchir le cap des 60 heures de "
        "participation cumulée. Certaines sous-commissions ont commencé leurs travaux : la participation "
        "de chacun reste nécessaire.\n\n"
        "Merci de :\n"
        "- consulter les informations de votre sous-commission : " + config.SITE_URL + "\n"
        "- compléter votre profil si des éléments manquent (CV, domaine de compétence) ;\n"
        "- poursuivre vos contributions aux travaux de votre tome.\n\n"
        "La coordination CNE-ITP\n"
    )


# ------------------------------------------------------------------ relances
RELANCES = {
    "A": {
        "titre": "Rappel d'accès : votre compte CNE-ITP",
        "htm": (
            "<p>Chère/Cher {nom},</p>"
            "<p>Un compte d'expert vous est attribué sur la plateforme numérique de la Commission "
            "nationale d'élaboration des normes ITP (CNE-ITP). Les travaux des sous-commissions ont "
            "commencé et votre participation est attendue.</p>"
            "<ul>"
            "<li>Connectez-vous à : {site}</li>"
            "<li>Identifiez-vous avec votre adresse e-mail professionnelle.</li>"
            "<li>Si vous avez perdu vos accès, utilisez la fonction « mot de passe oublié » de la "
            "plateforme. Ne communiquez jamais votre mot de passe à un tiers.</li>"
            "<li>Consultez ensuite les informations de votre sous-commission : {rattachement}</li>"
            "</ul>"
            "<p>Important : après votre première connexion, vous devez également <strong>compléter votre "
            "profil (CV au format PDF et domaines de compétence)</strong> et confirmer votre sous-commission, "
            "conformément au communiqué officiel de mise à jour disponible ici : {page}</p>"
            "<p>Nous comptons sur votre engagement.</p>"
            "<p class='sig'>La coordination CNE-ITP</p>"
        ),
        "txt": (
            "Chère/Cher {nom},\n\n"
            "Un compte d'expert vous est attribué sur la plateforme numérique de la Commission nationale "
            "d'élaboration des normes ITP (CNE-ITP). Les travaux des sous-commissions ont commencé et "
            "votre participation est attendue.\n\n"
            "- Connectez-vous à : {site}\n"
            "- Si vous avez perdu vos accès, utilisez la fonction « mot de passe oublié ».\n"
            "- Consultez ensuite les informations de votre sous-commission : {rattachement}\n"
            "- Important : complétez ensuite votre profil (CV au format PDF et domaines de compétence) et "
            "confirmez votre sous-commission, conformément au communiqué officiel : https://workalldomain.pythonanywhere.com/mise-a-jour-profil/\n\n"
            "Nous comptons sur votre engagement.\n\n"
            "La coordination CNE-ITP\n"
        ),
    },
    "B": {
        "titre": "Profil à compléter",
        "htm": (
            "<p>Chère/Cher {nom},</p>"
            "<p>Votre profil d'expert existe sur la plateforme CNE-ITP, mais des informations importantes "
            "manquent encore : le CV et/ou le domaine de compétence.</p>"
            "<ul>"
            "<li>Connectez-vous à : {site}</li>"
            "<li>Ouvrez votre profil et complétez les rubriques manquantes.</li>"
            "</ul>"
            "<p>Le CV au format PDF et les domaines de compétence sont obligatoires, conformément au "
            "communiqué officiel de mise à jour : {page}</p>"
            "<p>Un profil complet permet au bureau de votre sous-commission de bien vous situer dans les "
            "travaux en cours.</p>"
            "<p class='sig'>La coordination CNE-ITP</p>"
        ),
        "txt": (
            "Chère/Cher {nom},\n\n"
            "Votre profil d'expert existe sur la plateforme CNE-ITP, mais des informations importantes "
            "manquent encore : le CV et/ou le domaine de compétence.\n\n"
            "- Connectez-vous à : {site}\n"
            "- Ouvrez votre profil et complétez les rubriques manquantes.\n"
            "- Le CV au format PDF et les domaines de compétence sont obligatoires, conformément au communiqué officiel : https://workalldomain.pythonanywhere.com/mise-a-jour-profil/\n\n"
            "La coordination CNE-ITP\n"
        ),
    },
    "C": {
        "titre": "Vérification du rattachement de sous-commission",
        "htm": (
            "<p>Chère/Cher {nom},</p>"
            "<p>Nous n'avons pas de certitude sur le rattachement de votre sous-commission dans la "
            "plateforme. Les experts sont répartis en sept tomes : 0 — Socle commun (matériaux et essais), "
            "1 — Infrastructures de transport, 2 — Géotechnique et fondations, 3 — Ouvrages hydrauliques, "
            "4 — Réseaux divers et équipements techniques, 5 — Environnement, santé et sécurité, "
            "6 — Bâtiments courants et spéciaux.</p>"
            "<p>Merci de vérifier votre sous-commission ou groupe de travail : {site} puis de le "
            "sélectionner selon les règles de la plateforme. En cas de doute, contactez le président de "
            "votre sous-commission d'origine ou la coordination.</p>"
            "<p class='sig'>La coordination CNE-ITP</p>"
        ),
        "txt": (
            "Chère/Cher {nom},\n\n"
            "Nous n'avons pas de certitude sur le rattachement de votre sous-commission dans la "
            "plateforme. Les experts sont répartis en sept tomes.\n\n"
            "- Vérifiez et sélectionnez votre sous-commission : {site}\n"
            "- En cas de doute, contactez le président de votre sous-commission d'origine.\n\n"
            "La coordination CNE-ITP\n"
        ),
    },
    "D": {
        "titre": "Reprise des travaux de votre sous-commission",
        "htm": (
            "<p>Chère/Cher {nom},</p>"
            "<p>Les données de la plateforme n'enregistrent pas d'activité récente de votre part. Les "
            "travaux d'élaboration des normes se poursuivent au sein des sous-commissions.</p>"
            "<p>Merci de reprendre contact avec le bureau de votre sous-commission ({rattachement}) afin "
            "de participer aux travaux en cours.</p>"
            "<ul><li>Plateforme : {site}</li></ul>"
            "<p>Nous nous réjouissons de votre retour au travail commun.</p>"
            "<p class='sig'>La coordination CNE-ITP</p>"
        ),
        "txt": (
            "Chère/Cher {nom},\n\n"
            "Les données de la plateforme n'enregistrent pas d'activité récente de votre part. Les "
            "travaux d'élaboration des normes se poursuivent au sein des sous-commissions.\n\n"
            "- Reprenez contact avec le bureau de votre sous-commission : {rattachement}\n"
            "- Plateforme : {site}\n\n"
            "La coordination CNE-ITP\n"
        ),
    },
}


def relance(cas: str, exp) -> str:
    gab = RELANCES[cas]
    corps = gab["htm"].format(nom=_ech(exp["nom_complet"].strip()), site=config.SITE_URL,
                              rattachement=_ech(_rattachement(exp)), page=PAGE_MAJ)
    return _page(gab["titre"], corps)


def relance_txt(cas: str, exp) -> str:
    gab = RELANCES[cas]
    return gab["txt"].format(nom=exp["nom_complet"].strip(), site=config.SITE_URL,
                             rattachement=_rattachement(exp), page=PAGE_MAJ)


def message_mise_a_jour(exp) -> tuple:
    """Message dédié « mise à jour obligatoire » (gabarits HTML + texte)."""
    nom = exp["nom_complet"].strip()
    intro_h = (
        "<p>Chère/Cher {nom},</p>"
        "<p>Votre dossier d'expert appelle une action de votre part : votre profil sur la plateforme "
        "n'est pas encore à jour (information de profil, CV, domaine de compétence, confirmation "
        "d'affectation).</p>"
    )
    intro_t = "Chère/Cher {nom},\n\nVotre dossier d'expert appelle une action de votre part : votre profil sur la plateforme n'est pas encore à jour (information de profil, CV, domaine de compétence, confirmation d'affectation).\n"
    htm = _page("Mise à jour obligatoire de votre profil expert",
                intro_h.format(nom=_ech(nom)) + _HTML_MAJ_HTM.format(page=_ech(PAGE_MAJ)),
                pied_note="Réf. : communiqué « Mise à jour des profils experts » publié sur la plateforme.")
    txt = intro_t.format(nom=nom) + _TXT_MAJ_TXT.format(site=PAGE_MAJ) + "\nLa coordination CNE-ITP\n"
    return htm, txt


# ------------------------------------------------------------------ rapport président
def corps_rapport_president(info, indicateurs) -> str:
    b = [
        "<p>Monsieur le Président,</p>",
        "<p>Dans le cadre du suivi des activités de la Commission nationale d'élaboration des normes ITP, "
        "nous vous transmettons la situation actualisée des experts relevant de votre sous-commission.</p>",
        "<p>Les données ont été croisées avec les listes officielles de nomination et les informations "
        "enregistrées dans la plateforme. <em>État de la base : " + config.TIMESTAMP_SOURCE + ".</em></p>",
        "<p><b>Sous-commission :</b> " + _ech(info["nom"]) + " — Tome %d (%s)</p>" % (info["tome"], _ech(info["code"])),
        "<p><b>Président enregistré :</b> " + _ech(info["president_nom"] or "non établi") + "</p>",
        "<h3>Tableau récapitulatif</h3>",
        "<table><tr><th>Indicateur</th><th>Valeur</th></tr>",
    ]
    for lab, val in indicateurs:
        b.append("<tr><td>%s</td><td><b>%s</b></td></tr>" % (_ech(lab), val))
    b.append("</table>")

    def liste(titre, items):
        return ("<h3>" + titre + "</h3>" +
                ("<ul>" + "".join("  <li>%s</li>" % i for i in items) + "</ul>")
                if items else "<h3>" + titre + "</h3><p>Aucun cas à relever.</p>")

    b.append(liste("A. Experts nommés, mais absents de la base", [
        "%s — référence : communiqué n°003, annexe 2, page %s"
        % (_ech(n["nom_officiel"]), _ech(n["page_communique"]))
        for n in info["nomines_absents_base"]]))
    b.append(liste("B. Experts présents dans la base, mais absents des communiqués", [
        "%s (identifiant %s) — rattachement dans la plateforme : %s — vérification administrative souhaitée"
        % (_ech(r["expert"]["nom_complet"]), r["expert"]["id"],
           _ech("/".join(r["expert"]["codes_annexe2"] or r["expert"]["codes_base"] or ["—"])))
        for r in info["en_base_absents_communiques"]]))
    b.append(liste("C. Experts n'ayant jamais enregistré de connexion", [
        "%s (identifiant %s) — %s"
        % (_ech(r["expert"]["nom_complet"]), r["expert"]["id"], _ech(r["expert"]["profil_etat_estime_au_02_11"]))
        for r in info["jamais_connectes"]]))
    b.append(liste("D. Experts ayant un profil incomplet", [
        "%s (identifiant %s) — %s"
        % (_ech(r["expert"]["_nom"] if False else r["expert"]["nom_complet"]), r["expert"]["id"], _ech(
            "; ".join(
                (["CV non déposé"] if r["expert"]["cv_depose"].strip().lower() != "oui" else []) +
                (["domaine de compétence absent"] if r["expert"]["specialites_renseignees"].strip().lower() != "oui" else [])
            ) or "informations obligatoires à préciser"))
        for r in info["profil_incomplet"]]))
    b.append(liste("E. Experts actifs", [
        "%s (identifiant %s) — sessions suivies : %d ; temps d'activité suivi : %.2f min"
        % (_ech(r["expert"]["nom_complet"]), r["expert"]["id"], r["expert"]["sessions"], r["expert"]["minutes"])
        for r in info["actifs"]]))
    b.append(liste("F. Correspondances incertaines", [
        "%s (identifiant %s) — %s"
        % (_ech(r["expert"]["nom_complet"]), r["expert"]["id"],
           _ech(r["motif_anomalie"] or ("rattachement à vérifier (" + r["expert"]["situation_rapprochement"] + ")")))
        for r in info["rattachement_incertain"]]))
    b.append("<p>Nous vous invitons à prendre les dispositions utiles pour sensibiliser les membres "
             "concernés et faciliter leur participation aux travaux déjà engagés au sein de votre "
             "sous-commission.</p>")
    b.append("<p class='sig'>La coordination CNE-ITP</p>")
    return _page("Rapport confidentiel — " + info["nom"], "".join(b),
                 "Confidentiel : destiné exclusivement au président de la sous-commission concernée. "
                 "Données arrêtées au " + config.TIMESTAMP_SOURCE + ".")
