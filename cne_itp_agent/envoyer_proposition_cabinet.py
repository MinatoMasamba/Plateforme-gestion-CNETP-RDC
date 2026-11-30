# -*- coding: utf-8 -*-
"""Envoi du rapport & proposition vidéoconférence au seul edmasamba100@gmail.com."""
import email.utils
import os
import sys
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from src import config, envoi  # noqa: E402

DESTINATAIRE = "edmasamba100@gmail.com"
SUFFIXE = "CABINET-2026-11-26"
OBJET = ("CNE-ITP | Rapport & proposition — Participation en vidéoconférence à l'atelier "
         "du 30 novembre 2026")
PDF = str(config.PDF_DIR / "communiques" /
          "Rapport_Proposition_Videoconference_Cabinet_2026-11-26.pdf")

TEXTE = """Bonjour Monsieur Masamba,

Veuillez trouver ci-joint le rapport et la proposition relatifs à la participation à distance
par vidéoconférence à l'atelier de formation du 30 novembre 2026, destiné au Cabinet.

Le document présente le contexte, les conditions d'éligibilité, les modalités techniques, la
procédure de justification et de validation, la comptabilisation des présences, la gouvernance,
les risques et une recommandation.

Cordialement,
EcoSysRDC & Secrétariat Technique
"""

HTML = """<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>
<style>body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.6}
.bandeau{background:#1f3864;color:#fff;padding:14px 20px;text-align:center}
.bandeau h2{margin:0;font-size:18px}.corps{padding:16px 20px}
.pied{background:#f2f4f8;padding:10px 20px;font-size:11px;color:#555}.sig{margin-top:18px}</style>
</head><body>
<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>
<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>
<div class='corps'>
<p>Bonjour Monsieur Masamba,</p>
<p>Veuillez trouver ci-joint le <b>rapport et la proposition</b> relatifs à la participation à
distance par vidéoconférence à l'atelier de formation du <b>30 novembre 2026</b>, destiné au
Cabinet.</p>
<p>Le document présente le contexte, les conditions d'éligibilité, les modalités techniques, la
procédure de justification et de validation, la comptabilisation des présences, la gouvernance,
les risques et une recommandation.</p>
<p class='sig'>Cordialement,<br><b>EcoSysRDC &amp; Secrétariat Technique</b></p>
</div>
<div class='pied'>Communication institutionnelle · CNE-ITP · 26/11/2026</div>
</body></html>"""


def construire():
    msg = MIMEMultipart("mixed")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = DESTINATAIRE
    msg["Subject"] = OBJET
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Organization"] = "CNE-ITP — République démocratique du Congo"
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(TEXTE, "plain", "utf-8"))
    alt.attach(MIMEText(HTML, "html", "utf-8"))
    msg.attach(alt)
    part = MIMEApplication(open(PDF, "rb").read(), _subtype="pdf")
    part.add_header("Content-Disposition", "attachment",
                    filename="Rapport_Proposition_Videoconference_Cabinet_2026-11-26.pdf")
    msg.attach(part)
    return {"categorie": "proposition", "suffixe": SUFFIXE, "adresse": DESTINATAIRE,
            "contenu": msg.as_bytes()}


if __name__ == "__main__":
    res = envoi.envoyer_tous([construire()], categories="proposition",
                             reporter=lambda c, a, e: print("[proposition] %s : %s" % (a, e),
                                                            flush=True))
    print("Résultat :", res, flush=True)
