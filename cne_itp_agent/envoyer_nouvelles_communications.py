# -*- coding: utf-8 -*-
"""Campagnes « applications corrigées » (experts) et « courrier présidents ».

Historique séparé pour ne pas entrer en collision avec la campagne en cours :
les clés sont fusionnées dans l'historique principal après la fin des processus.
"""
import csv
import email.utils
import os
import re
import sys
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from src import config, envoi  # noqa: E402

config.HISTORIQUE = config.BASE_DIR / "historique_nouvelles.json"

EXCLUS = {"ngoiechadrack2@gmail.com", "eded@gmail.com", "rempuru@yaoo.fr"}
ST = "e.luwenga@yahoo.fr"
SUFFIXE = "APP-2026-11-23"
PDF = config.PDF_DIR / "communiques"
COMMUNIQUE = str(PDF / "Communique_versions_corrigees_2026-11-23.pdf")
COURRIER = str(PDF / "Courrier_presidents_sous_commissions_2026-11-23.pdf")
GUIDE = str(PDF / "Guide_installation_prise_en_main_CNE-ITP.pdf")

OBJET_EXPERTS = "CNE-ITP | Applications corrigées — installation, connexion et prise en main"
OBJET_PRESIDENTS = "CNE-ITP | Courrier officiel — Réunions des sous-commissions (semaine du 23 novembre 2026)"

STYLE = ("body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.55}"
         ".bandeau{background:#1f3864;color:#fff;padding:14px 20px;text-align:center}"
         ".bandeau h2{margin:0;font-size:18px}.corps{padding:16px 20px}"
         ".maj-titre{background:#f2f4f8;border-left:4px solid #1f3864;padding:8px 12px;"
         "font-weight:bold;color:#1f3864}.pied{background:#f2f4f8;padding:10px 20px;"
         "font-size:11px;color:#555}.sig{margin-top:18px}")

PARAS_EXPERTS = [
    "Nous vous informons que les <strong>versions corrigées de l'application CNE-ITP</strong> "
    "sont désormais disponibles pour Android et Windows.",
    "Les liens de téléchargement ouvrent la <strong>page de connexion</strong> de la plateforme : "
    "connectez-vous avec vos identifiants habituels, puis lancez le téléchargement. "
    "Les utilisateurs d'iPhone peuvent, dans l'intervalle, utiliser la version Web.",
    "Nous rappelons que <strong>la plateforme constitue le cadre de référence pour programmer et "
    "enregistrer les réunions de travail</strong> ainsi que les présences. Les états de participation "
    "contribuent au traitement des jetons de présence.",
    "Une formation d'accompagnement sera prochainement organisée. En cas de difficulté, signalez-la "
    "par mail en joignant, si possible, une capture d'écran illustrant le problème rencontré.",
    "Nous vous remercions pour votre collaboration et votre engagement.",
]

PARAS_PRESIDENTS = [
    "Dans le cadre de la consolidation des activités de la Commission nationale d'élaboration des "
    "normes des Infrastructures et Travaux publics, nous vous rappelons l'importance de l'utilisation "
    "effective de la plateforme numérique comme instrument central de coordination et de suivi.",
    "Les <strong>sept sous-commissions sont appelées à organiser chacune au moins une réunion de "
    "travail au cours de la semaine du 23 novembre 2026</strong>, en veillant à leur programmation et "
    "à leur enregistrement sur la plateforme CNE-ITP.",
    "Des <strong>versions corrigées des applications</strong> sont mises à votre disposition. Les liens "
    "ouvrent la page de connexion : connectez-vous avec vos identifiants, puis lancez le téléchargement. "
    "Les utilisateurs d'iPhone peuvent utiliser la version Web.",
    "Nous recommandons à chaque responsable de vérifier l'installation de l'application et l'accès à "
    "son espace personnel avant la programmation de sa réunion.",
    "L'équipe technique d'<strong>ECOSYS RDC</strong> reste mobilisée pour vous assister. Toute "
    "difficulté doit être signalée rapidement au support, avec une capture d'écran si possible.",
    "Nous vous remercions pour votre collaboration et votre engagement.",
]


def _paras(paras):
    return "".join("<p>%s</p>" % p for p in paras)


def html(salutation, paras, signature, pied):
    return ("<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            "<title>CNE-ITP</title><style>%s</style></head><body>"
            "<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>"
            "<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>"
            "<div class='corps'><p>%s</p>%s"
            "<p class='sig'>%s</p></div>"
            "<div class='pied'>%s</div></body></html>"
            % (STYLE, salutation, _paras(paras), signature, pied))


def texte(salutation, paras, signature, pied):
    lignes = [re.sub(r"<[^>]+>", "", p) for p in paras]
    return salutation + "\n\n" + "\n\n".join(lignes) + "\n\n" + signature + "\n\n" + pied


def _ecrire(chemin, donnees, essais=6):
    import time
    for i in range(essais):
        try:
            with open(chemin, "wb") as f:
                f.write(donnees)
            return
        except OSError:
            if i == essais - 1:
                raise
            time.sleep(1.5 * (i + 1))


def construire(nom, adresse, objet, salutation, paras, signature, pied, pieces, cat):
    msg = MIMEMultipart("mixed")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = adresse
    msg["Subject"] = objet
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Organization"] = "CNE-ITP — République démocratique du Congo"
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(texte(salutation, paras, signature, pied), "plain", "utf-8"))
    alt.attach(MIMEText(html(salutation, paras, signature, pied), "html", "utf-8"))
    msg.attach(alt)
    for chemin in pieces:
        part = MIMEApplication(open(chemin, "rb").read(), _subtype="pdf")
        part.add_header("Content-Disposition", "attachment", filename=os.path.basename(chemin))
        msg.attach(part)
    return {"categorie": cat, "suffixe": SUFFIXE, "adresse": adresse, "contenu": msg.as_bytes()}


def destinataires_experts():
    vus, out = set(), []
    with open(os.path.join(BASE, "data", "experts.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            mail = (r.get("email") or "").strip().lower()
            if not mail or "@" not in mail or mail in vus or mail in EXCLUS:
                continue
            vus.add(mail)
            out.append((r.get("nom_complet", ""), mail))
    if ST not in vus:
        out.append(("Secrétariat technique", ST))
    return out


# Adresse de repli tolérée uniquement pour les courriers présidentiels (SC-OH).
REPLI_PRESIDENT = {"SC-OH": "rempuru@yaoo.fr"}


def destinataires_presidents():
    out = []
    with open(os.path.join(BASE, "data", "presidences.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            code = (r.get("code_officiel_annexe") or "").strip()
            mail = (r.get("email_president_si_non_suspect") or "").strip().lower()
            nom = (r.get("president_enregistre") or "").strip()
            if not mail or "@" not in mail:
                mail = REPLI_PRESIDENT.get(code, "")
            if not mail or "@" not in mail:
                continue
            out.append((nom, mail))
    return out


def main(faire_experts=True, faire_presidents=True):
    pied = "Communication institutionnelle · EcoSysRDC · 23/11/2026"
    sig = "EcoSysRDC<br>Support technique de la CNE-ITP"

    if faire_presidents:
        presidents = []
        for nom, mail in destinataires_presidents():
            salutation = ("Monsieur le Président," if not nom
                          else "Monsieur %s," % nom.split(" ")[0].capitalize())
            presidents.append(construire(nom, mail, OBJET_PRESIDENTS, salutation,
                                         PARAS_PRESIDENTS, sig, pied, [COURRIER, GUIDE], "presidents"))
        print("Campagne présidents : %d messages" % len(presidents), flush=True)
        res = envoi.envoyer_tous(presidents, categories="presidents",
                                 reporter=lambda c, a, e: print("[presidents] %s : %s" % (a, e), flush=True))
        print("Résultat présidents :", res, flush=True)

    if faire_experts:
        experts = []
        for nom, mail in destinataires_experts():
            prenom = (nom or "").strip().split(" ")[0].capitalize() if nom else "Expert"
            experts.append(construire(nom, mail, OBJET_EXPERTS, "Chère/Cher %s," % prenom,
                                      PARAS_EXPERTS, sig, pied, [COMMUNIQUE, GUIDE], "communique"))
        print("Campagne experts : %d messages" % len(experts), flush=True)
        res = envoi.envoyer_tous(experts, categories="communique",
                                 reporter=lambda c, a, e: print("[experts] %s : %s" % (a, e), flush=True))
        print("Résultat experts :", res, flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--presidents":
        main(faire_experts=False, faire_presidents=True)
    elif mode == "--experts":
        main(faire_experts=True, faire_presidents=False)
    else:
        main()
