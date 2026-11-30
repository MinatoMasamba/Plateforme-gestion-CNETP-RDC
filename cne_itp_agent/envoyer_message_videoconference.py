# -*- coding: utf-8 -*-
"""Message d'information : participation en vidéoconférence à l'atelier du 30/11/2026.

Adapté du Communiqué n°010/CNE-ITP/CT/2026 et personnalisé par expert.
Envoi en mémoire, sans pièce jointe.
"""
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
SUFFIXE = "VIDEOCONF-2026-11-26"
OBJET = ("CNE-ITP | Atelier du 30 novembre 2026 — Participation en vidéoconférence "
         "et justification de présence")

STYLE = ("body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.6}"
         ".bandeau{background:#1f3864;color:#fff;padding:14px 20px;text-align:center}"
         ".bandeau h2{margin:0;font-size:18px}.corps{padding:16px 20px}"
         ".note{background:#eef2fa;border-left:4px solid #1f3864;padding:10px 14px;margin:12px 0}"
         ".pied{background:#f2f4f8;padding:10px 20px;font-size:11px;color:#555}.sig{margin-top:18px}")

PARAS = [
    "Conformément au <strong>communiqué n°10</strong> qui vient d'être publié, relatif à "
    "l'atelier de formation des Sous-Commissions et Groupes de Travail du "
    "<strong>lundi 30 novembre 2026</strong>, nous tenons à vous informer de ce qui suit :",
    "Pour les membres de votre sous-commission qui se trouvent à l'extérieur du pays, il est "
    "désormais possible de participer à l'atelier en <strong>vidéoconférence</strong>.",
    "Vous pourrez ainsi interagir avec les autres participants, poser vos questions par écrit "
    "ou à l'oral, et suivre en direct tout ce qui se passera. <strong>Votre présence sera "
    "comptabilisée.</strong>",
    "Cette disposition est une <strong>exception réservée uniquement aux personnes qui sont à "
    "l'étranger</strong>.",
    "Pour cela, la <strong>justification de votre présence à l'étranger doit être écrite et "
    "transmise au Secrétariat Technique</strong>.",
    "De même, si une personne qui se trouve ici ne peut malheureusement pas être présente, sa "
    "justification doit être écrite et apportée au Secrétariat Technique pour validation.",
    "Sans justification validée, vous serez considéré comme <strong>absent</strong>.",
    "Merci pour votre compréhension.",
]


def _html(salutation):
    corps = "".join("<p>%s</p>" % p for p in PARAS)
    return ("<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            "<title>Participation en vidéoconférence — CNE-ITP</title><style>%s</style></head><body>"
            "<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>"
            "<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>"
            "<div class='corps'><p>%s</p>%s"
            "<p class='sig'>Cordialement,<br><strong>EcoSysRDC &amp; Secrétariat Technique</strong></p></div>"
            "<div class='pied'>Communication institutionnelle · CNE-ITP · 26/11/2026</div>"
            "</body></html>" % (STYLE, salutation, corps))


def _texte(salutation):
    lignes = [re.sub(r"<[^>]+>", "", p) for p in PARAS]
    return (salutation + "\n\n" + "\n\n".join(lignes) +
            "\n\nCordialement,\nEcoSysRDC & Secrétariat Technique")


def construire(adresse, salutation):
    msg = MIMEMultipart("alternative")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = adresse
    msg["Subject"] = OBJET
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Organization"] = "CNE-ITP — République démocratique du Congo"
    msg.attach(MIMEText(_texte(salutation), "plain", "utf-8"))
    msg.attach(MIMEText(_html(salutation), "html", "utf-8"))
    return {"categorie": "communique", "suffixe": SUFFIXE, "adresse": adresse,
            "contenu": msg.as_bytes()}


def charger_destinataires():
    vus, out = set(), []
    with open(os.path.join(BASE, "data", "experts.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            mail = (r.get("email") or "").strip().lower()
            if not mail or "@" not in mail or mail in vus or mail in EXCLUS:
                continue
            vus.add(mail)
            out.append((r.get("nom_complet", "").strip(), mail))
    if ST not in vus:
        out.append(("Secrétariat technique", ST))
    return out


def main(shard=0, total=1):
    dest = charger_destinataires()
    if total > 1:
        dest = [d for i, d in enumerate(dest) if i % total == shard]
    messages = []
    for nom, mail in dest:
        if nom:
            salutation = "Bonjour / Bonsoir, très cher expert %s," % nom
        else:
            salutation = "Bonjour / Bonsoir, très cher expert,"
        messages.append(construire(mail, salutation))
    print("Message vidéoconférence — shard %d/%d : %d messages" % (shard, total, len(messages)),
          flush=True)
    res = envoi.envoyer_tous(messages, categories="communique",
                             reporter=lambda c, a, e: print("[videoconf-%d] %s : %s"
                                                            % (shard, a, e), flush=True))
    print("Résultat shard %d :" % shard, res, flush=True)


if __name__ == "__main__":
    import shutil
    shard, total = 0, 1
    if "--shard" in sys.argv:
        shard = int(sys.argv[sys.argv.index("--shard") + 1])
        total = int(sys.argv[sys.argv.index("--total") + 1])
        principal = config.HISTORIQUE
        propre = config.BASE_DIR / ("historique_videoconf_shard_%d.json" % shard)
        if propre.exists():
            propre.unlink()
        if principal.exists():
            shutil.copy(principal, propre)
        config.HISTORIQUE = propre
    main(shard, total)
