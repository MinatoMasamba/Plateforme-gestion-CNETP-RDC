# -*- coding: utf-8 -*-
"""Fusion des gabarits avec les donnees : brouillons .eml, PDF d'aperçu, CSV de suivi."""
import csv
import email.utils
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import json
import re

from . import config, gabarits, pdf as pdfs
from .analyse import cas_relance
from .data import TOITRES

_RAYSTRIP = re.compile(r"<[^>]+>")


def texte_depuis_html(htm: str) -> str:
    txt = re.sub(r"<(p|div|li|h3)\b", "\n<", htm)
    txt = _RAYSTRIP.sub("", txt)
    txt = re.sub(r"\n\s*\n+", "\n\n", txt)
    return txt.strip()


def _eml(adresse, objet, htm, texte, pieces=None, extra_headers=None):
    msg = MIMEMultipart("alternative")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = adresse
    msg["Subject"] = objet
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Organization"] = "CNE-ITP — République démocratique du Congo"
    if extra_headers:
        for k, v in extra_headers.items():
            msg[k] = v
    msg.attach(MIMEText(texte, "plain", "utf-8"))
    msg.attach(MIMEText(htm, "html", "utf-8"))
    if pieces:
        for chemin, type_contenu in pieces:
            part = MIMEApplication(open(chemin, "rb").read(), _subtype=type_contenu)
            part.add_header("Content-Disposition", "attachment", filename=chemin.split("/")[-1])
            msg.attach(part)
    return msg


def ecrire_brouillon(dest, objet, htm, texte, categories, pieces=None, extra_headers=None):
    msg = _eml(dest, objet, htm, texte, pieces, extra_headers)
    fichier_pdf_nom = categories.lower() + "_%s" % re.sub(r"[^a-z0-9]+", "_", dest.lower())
    chemin = str(config.BROUILLONS_DIR / (fichier_pdf_nom + ".eml"))
    open(chemin, "wb").write(msg.as_bytes())
    return chemin


def construire_messages(bundle, par_tome, statuts):
    """Rend {'bilan': [...], 'relances': [...], 'presidents': [...], 'exclusions': [...],
    'anomalies': [...]}

    statuts : libellélisation des cas par expert (configature) — calcule ici.
    """
    brouillons = {"bilan": [], "relances": [], "presidents": [], "exclusions": [], "anomalies": []}
    emails_partages = bundle["emails_partages"]
    destinataires_bilan = []
    destinataires_tom = set()
    for e in bundle["experts"]:
        nom = e["nom_complet"]
        mail = e["email"]
        motif = e["reg"]["motif_anomalie"]
        raison = None
        if nom.strip().lower() == "masamba .":
            raison = "nom de test suspect (« MASAMBA . »)"
        elif "adresse partagée" in motif:
            raison = "adresse partagée par plusieurs comptes (ids %s)" % ", ".join(emails_partages[mail])
        elif "domaine probablement erroné" in motif:
            raison = "domaine probablement erroné (" + mail + ")"
        if raison:
            brouillons["exclusions"].append({"nom": nom, "email": mail, "motif": raison,
                                              "id": e["id"]})
            continue
        if mail in destinataires_tom:
            brouillons["exclusions"].append({"nom": nom, "email": mail,
                                             "motif": "doublon d'adresse déjà programmé", "id": e["id"]})
            continue
        destinataires_tom.add(mail)
        destinataires_bilan.append(e)

    bilans = []
    for e in destinataires_bilan:
        htm = gabarits.bilan()
        txt = gabarits.bilan_texte()
        chemin = ecrire_brouillon(e["email"], gabarits.BILAN_OBJET, htm, txt,
                                  categories="bilan")
        bilans.append({"id": e["id"], "nom": e["nom_complet"], "email": e["email"],
                       "tome": e["reg"]["tome"], "eml": chemin, "cas": None})
    brouillons["bilan"] = bilans

    relances = {"A": [], "B": [], "C": [], "D": []}
    noms_vus = set()
    for e in destinataires_bilan:
        partage = e["email"] in emails_partages
        motif = e["reg"]["motif_anomalie"]
        cas = cas_relance(e)
        if cas is None:
            continue
        if partage or "domaine probablement erroné" in motif:
            brouillons["anomalies"].append({"id": e["id"], "nom": e["nom_complet"], "email": e["email"],
                                            "motif": motif, "cas_initiale": cas})
            continue
        if e["reg"]["noms_doublons"]:
            homony = e["reg"]["noms_doublons"]
            if len(homony) > 1 and e["id"] not in noms_vus and homony[0] != e["id"]:
                noms_vus.add(homony[0])
                continue
            noms_vus.add(e["id"])
        cuer = gabarits.relance(cas, e)
        cuer_txt = gabarits.relance_txt(cas, e)
        chemin = ecrire_brouillon(e["email"], gabarits.RELANCE_OBJETS[cas], cuer, cuer_txt,
                                  categories="relance")
        relances[cas].append({"id": e["id"], "nom": e["nom_complet"], "email": e["email"],
                              "tome": e["reg"]["tome"], "eml": chemin, "cas": cas})
    for cas, lst in relances.items():
        brouillons["relances"].extend(lst)
    brouillons["relances_par_cas"] = relances

    # ---- rapports presidents : adresse de repli depuis le compte expert si le mandant est suspecte ----
    for t in sorted(par_tome):
        info = par_tome[t]
        mail_president = info["president_email"]
        if info["president_nom"] and not mail_president and info["president_id"]:
            e = next((e for e in bundle["experts"] if e["id"] == info["president_id"]), None)
            if e is not None:
                mail_president = e["email"]
                info["president_email"] = mail_president
                info["president_statut"] = (
                    info["president_statut"]
                    + " | adresse prise sur le compte expert n°" + e["id"]
                    + " (" + (e["reg"]["motif_anomalie"] or "suspecte") + ")\u2014 inclus sur instruction "
                    "expresse du responsable, signalé à contrôler")
        if not info["president_nom"] or not mail_president:
            continue
        indicateurs = indicateur_table(info)
        nom_pdf = pdfs.rapport_president_pdf(info)
        chemin_pdf = str(config.PDF_DIR / nom_pdf)
        corps = gabarits.corps_rapport_president(info, indicateurs)
        txt = texte_depuis_html(corps)
        chemin = ecrire_brouillon(mail_president, gabarits.RAPPORT_OBJET, corps, txt, categories="president",
                                  pieces=[(chemin_pdf, "pdf")],
                                  extra_headers={"X-CNE-ITP-Statut-Adresse": info["president_statut"]})
        brouillons["presidents"].append({
            "tome": t, "code": info["code"], "president": info["president_nom"],
            "email": mail_president, "statut": info["president_statut"], "pdf": nom_pdf,
            "eml": chemin,
        })
    return brouillons


def indicateur_table(info):
    return [
        ("Experts officiellement répertoriés",
         str(len(info["presentes_deux_sources"]) + len(info["en_base_absents_communiques"]) +
             len(info["nomines_absents_base"]))),
        ("Experts enregistrés dans la plateforme",
         str(len(info["presentes_deux_sources"]) + len(info["en_base_absents_communiques"]))),
        ("Experts présents dans les deux sources", str(len(info["presentes_deux_sources"]))),
        ("Experts uniquement dans les communiqués", str(len(info["nomines_absents_base"]))),
        ("Experts uniquement dans la base", str(len(info["en_base_absents_communiques"]))),
        ("Experts jamais connectés", str(len(info["jamais_connectes"]))),
        ("Experts avec profil incomplet", str(len(info["profil_incomplet"]))),
        ("Experts actifs", str(len(info["actifs"]))),
        ("Temps d'activité cumulé (suivi)", "%.2f min (~%.2f h)" % (info["minutes"], info["minutes"] / 60.0)),
    ]


def csv_suivi(bundle, brouillons, par_tome):
    chemin = config.CSV_DIR / "situation_experts.csv"
    colonnes = ["expert_id", "nom_complet", "email", "tome", "code_sc", "nom_sc",
                "fonction_mandat_base", "sous_commission_base", "sous_commission_annexe_2",
                "situation_rapprochement", "date_creation_compte", "derniere_connexion",
                "profil_etat_02_11", "cv_depose", "specialites", "nb_sessions",
                "minutes_suivies", "nouveau_depuis_22_10", "cas_relance", "bilan_prg",
                "relance_prg", "motif_anomalie", "elem_partage"]
    par_email_bilan = {m["email"]: m for m in brouillons["bilan"]}
    par_email_relance = {m["email"]: m for m in brouillons["relances"]}
    rows = []
    for e in bundle["experts"]:
        reg = e["reg"]
        t = reg["tome"]
        nom_sc = TOITRES[t][1] if t is not None else ""
        code_sc = TOITRES[t][0] if t is not None else ""
        cas = cas_relance(e) or ""
        rows.append({
            "expert_id": e["id"], "nom_complet": e["nom_complet"], "email": e["email"],
            "tome": "" if t is None else t, "code_sc": code_sc, "nom_sc": nom_sc,
            "fonction_mandat_base": e["fonction_mandat_base"],
            "sous_commission_base": e["sous_commission_base"],
            "sous_commission_annexe_2": e["sous_commission_annexe_2"],
            "situation_rapprochement": e["situation_rapprochement"],
            "date_creation_compte": e["cree_le"], "derniere_connexion": e["derniere_connexion"],
            "profil_etat_02_11": e["profil_etat_estime_au_02_11"],
            "cv_depose": e["cv_depose"], "specialites": e["specialites_renseignees"],
            "nb_sessions": e["sessions"], "minutes_suivies": e["minutes"],
            "nouveau_depuis_22_10": e["nouveau_depuis_22_10"],
            "cas_relance": cas,
            "bilan_prg": "oui" if e["email"] in par_email_bilan else "",
            "relance_prg": par_email_relance[e["email"]]["cas"] if e["email"] in par_email_relance else "",
            "motif_anomalie": reg["motif_anomalie"],
            "elem_partage": "oui" if reg["email_partage"] else "",
        })
    with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonnes, delimiter=";")
        w.writeheader()
        w.writerows(rows)
    return chemin
