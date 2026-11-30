# -*- coding: utf-8 -*-
"""Communiqué « La plateforme est active — vos activités sont comptabilisées »."""
import csv
import email.utils
import os
import re
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from src import config, envoi  # noqa: E402

EXCLUS = {"ngoiechadrack2@gmail.com", "eded@gmail.com", "rempuru@yaoo.fr"}
ST = "e.luwenga@yahoo.fr"
SUFFIXE = "ACTIFS-2026-11-17"
OBJET = "CNE-ITP | Communiqué — La plateforme est active · activités comptabilisées"
BROUILLONS = config.BROUILLONS_DIR
BROUILLONS.mkdir(parents=True, exist_ok=True)

STYLE = ("body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.55}"
         ".bandeau{background:#1f3864;color:#fff;padding:14px 20px;text-align:center}"
         ".bandeau h2{margin:0;font-size:18px}.corps{padding:16px 20px}"
         ".maj-titre{background:#f2f4f8;border-left:4px solid #1f3864;padding:8px 12px;"
         "font-weight:bold;color:#1f3864}.pied{background:#f2f4f8;padding:10px 20px;"
         "font-size:11px;color:#555}.sig{margin-top:18px}")

PARAS = [
    "Nous vous informons que la <strong>plateforme est active</strong> et que "
    "<strong>toutes vos activités y sont comptabilisées</strong>.",
    "Nous avons remarqué que certains experts qui étaient actifs le sont de moins en moins, "
    "tandis que certains qui n'étaient pas actifs commencent à se connecter et à travailler. "
    "Cela peut être une bonne chose comme une mauvaise chose.",
    "Vu que la <strong>formation pour le travail de normalisation</strong> commencera dans "
    "<strong>environ un mois</strong>, il serait mieux que tous les experts aient déjà de bonnes "
    "bases sur le logiciel qu'ils vont utiliser, et qu'ils aient tous déjà le même niveau.",
    "Les personnes qui rencontrent des difficultés doivent les signaler par mail et, si possible, "
    "joindre une capture d'écran pour illustrer le problème rencontré.",
    "Merci à tous de rester actifs sur la plateforme.",
]


def html(nom):
    prenom = (nom or "").strip().split(" ")[0].capitalize() if nom else "Expert"
    corps = "".join("<p>%s</p>" % p for p in PARAS)
    return ("<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            "<title>Communiqué officiel — plateforme active</title><style>%s</style></head><body>"
            "<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>"
            "<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>"
            "<div class='corps'><div class='maj-titre'>Communiqué officiel — La plateforme est active</div>"
            "<p>Chère/Cher %s,</p>%s"
            "<p class='sig'>EcoSysRDC<br>Consultant Emmany Luwenga</p></div>"
            "<div class='pied'>Communiqué officiel · EcoSysRDC · état au 17/11/2026<br>"
            "Généré le 17/11/2026 — message institutionnel automatique</div></body></html>"
            % (STYLE, prenom, corps))


def texte(nom):
    prenom = (nom or "").strip().split(" ")[0].capitalize() if nom else "Expert"
    lignes = [re.sub(r"<[^>]+>", "", p) for p in PARAS]
    return ("Chère/Cher %s,\n\n" % prenom + "\n\n".join(lignes) +
            "\n\nEcoSysRDC\nConsultant Emmany Luwenga\n\n"
            "Communiqué officiel · EcoSysRDC · état au 17/11/2026")


def charger_destinataires():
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


def construire(nom, adresse):
    msg = MIMEMultipart("alternative")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = adresse
    msg["Subject"] = OBJET
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg.attach(MIMEText(texte(nom), "plain", "utf-8"))
    msg.attach(MIMEText(html(nom), "html", "utf-8"))
    fichier = "communique_actifs_%s.eml" % re.sub(r"[^a-z0-9]+", "_", adresse)
    chemin = str(BROUILLONS / fichier)
    _ecrire(chemin, msg.as_bytes())
    return {"categorie": "communique", "suffixe": SUFFIXE, "adresse": adresse, "eml_path": chemin}


if __name__ == "__main__":
    dest = charger_destinataires()
    messages = [construire(n, a) for n, a in dest]
    print("Destinataires:", len(messages), flush=True)
    res = envoi.envoyer_tous(messages, categories="communique",
                             reporter=lambda c, a, e: print("[%s] %s : %s" % (c, a, e), flush=True))
    print("Résultat:", res, flush=True)
