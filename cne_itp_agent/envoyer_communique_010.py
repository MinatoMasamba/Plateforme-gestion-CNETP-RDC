# -*- coding: utf-8 -*-
"""Transmission du Communiqué n°010/CNE-ITP/CT/2026 à tous les experts.

Envoi en mémoire (aucun fichier .eml) pour éviter les erreurs d'écriture disque.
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

EXCLUS = {"ngoiechadrack2@gmail.com", "eded@gmail.com", "rempuru@yaoo.fr"}
ST = "e.luwenga@yahoo.fr"
SUFFIXE = "COMMUNIQUE-010-2026-11-25"
OBJET = ("CNE-ITP | Communiqué n°010 — Atelier de formation des Sous-Commissions et "
         "Groupes de Travail (30 novembre 2026)")
PDF = str(config.PDF_DIR / "communiques" / "Communique_010_CNE-ITP_CT_2026.pdf")

STYLE = ("body{font-family:Arial,Helvetica,sans-serif;color:#222;font-size:14px;line-height:1.55}"
         ".bandeau{background:#1f3864;color:#fff;padding:14px 20px;text-align:center}"
         ".bandeau h2{margin:0;font-size:18px}.corps{padding:16px 20px}"
         ".maj-titre{background:#f2f4f8;border-left:4px solid #1f3864;padding:8px 12px;"
         "font-weight:bold;color:#1f3864}.info{background:#eef2fa;border:1px solid #cfd8ea;"
         "padding:10px 14px;margin:12px 0}.info b{color:#1f3864}"
         ".pied{background:#f2f4f8;padding:10px 20px;font-size:11px;color:#555}.sig{margin-top:18px}")

PARAS = [
    "La Coordination Technique de la Commission Nationale d'Élaboration des Normes "
    "(CNE-ITP) porte à votre connaissance le <strong>Communiqué n°010/CNE-ITP/CT/2026</strong> "
    "relatif à la tenue de l'<strong>atelier de formation des Sous-Commissions et Groupes de "
    "Travail</strong>.",
    "L'atelier se tiendra le <strong>lundi 30 novembre 2026, de 08h00 à 16h30</strong>, dans la "
    "grande salle de l'<strong>Institut National des Arts (INA)</strong>, commune de Kasa-Vubu, à Kinshasa.",
    "Thème : « Appropriation commune de la doctrine normative, architecture documentaire et "
    "accélération des travaux de normalisation ».",
    "Les membres des Sous-Commissions et Groupes de Travail, les experts des structures du "
    "Ministère des Infrastructures et Travaux Publics ainsi que les experts indépendants sont "
    "concernés. Les <strong>Présidents, Vice-Présidents, Rapporteurs et Secrétaires</strong> des "
    "Sous-Commissions sont attendus en priorité.",
    "Chaque participant est prié de se présenter à l'accueil dès 08h00, muni d'une pièce "
    "d'identité, et de porter de façon visible le badge qui lui sera remis.",
    "Le communiqué officiel signé est joint à cet e-mail. Nous comptons sur votre présence "
    "effective, votre ponctualité et votre participation active.",
]


def _html(salutation):
    corps = "".join("<p>%s</p>" % p for p in PARAS)
    return ("<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            "<title>Communiqué n°010 — CNE-ITP</title><style>%s</style></head><body>"
            "<div class='bandeau'><h2>Commission nationale d'élaboration des normes ITP</h2>"
            "<div style='font-size:12px'>République démocratique du Congo — CNE-ITP</div></div>"
            "<div class='corps'><div class='maj-titre'>Communiqué n°010/CNE-ITP/CT/2026 — "
            "Atelier de formation</div><p>%s</p>%s"
            "<div class='info'><b>Date :</b> lundi 30 novembre 2026 · 08h00–16h30<br>"
            "<b>Lieu :</b> grande salle de l'Institut National des Arts (INA), Kasa-Vubu, Kinshasa<br>"
            "<b>Pièce jointe :</b> Communiqué officiel n°010 (PDF signé)</div>"
            "<p class='sig'>Support technique ECOSYS RDC<br>"
            "Accompagnement numérique de la CNE-ITP</p></div>"
            "<div class='pied'>Communication institutionnelle · CNE-ITP · 25/11/2026</div>"
            "</body></html>" % (STYLE, salutation, corps))


def _texte(salutation):
    lignes = [re.sub(r"<[^>]+>", "", p) for p in PARAS]
    return (salutation + "\n\n" + "\n\n".join(lignes) +
            "\n\nDate : lundi 30 novembre 2026 · 08h00–16h30\n"
            "Lieu : grande salle de l'Institut National des Arts (INA), Kasa-Vubu, Kinshasa\n"
            "Pièce jointe : Communiqué officiel n°010 (PDF signé)\n\n"
            "Support technique ECOSYS RDC\nAccompagnement numérique de la CNE-ITP")


_PDF_BYTES = None


def _pdf():
    global _PDF_BYTES
    if _PDF_BYTES is None:
        _PDF_BYTES = open(PDF, "rb").read()
    return _PDF_BYTES


def construire(adresse, salutation):
    msg = MIMEMultipart("mixed")
    msg["From"] = config.FROM_EMAIL
    msg["To"] = adresse
    msg["Subject"] = OBJET
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Organization"] = "CNE-ITP — République démocratique du Congo"
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(_texte(salutation), "plain", "utf-8"))
    alt.attach(MIMEText(_html(salutation), "html", "utf-8"))
    msg.attach(alt)
    part = MIMEApplication(_pdf(), _subtype="pdf")
    part.add_header("Content-Disposition", "attachment",
                    filename="Communique_010_CNE-ITP_CT_2026.pdf")
    msg.attach(part)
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
            out.append((r.get("nom_complet", ""), mail))
    if ST not in vus:
        out.append(("Secrétariat technique", ST))
    return out


def main(shard=0, total=1):
    dest = charger_destinataires()
    if total > 1:
        dest = [d for i, d in enumerate(dest) if i % total == shard]
    messages = []
    for nom, mail in dest:
        prenom = (nom or "").strip().split(" ")[0].capitalize() if nom else "Expert"
        messages.append(construire(mail, "Cher/Chère %s," % prenom))
    print("Communiqué n°010 — shard %d/%d : %d messages" % (shard, total, len(messages)),
          flush=True)
    res = envoi.envoyer_tous(messages, categories="communique",
                             reporter=lambda c, a, e: print("[communique010-%d] %s : %s"
                                                            % (shard, a, e), flush=True))
    print("Résultat shard %d :" % shard, res, flush=True)


if __name__ == "__main__":
    import shutil
    shard, total = 0, 1
    if "--shard" in sys.argv:
        shard = int(sys.argv[sys.argv.index("--shard") + 1])
        total = int(sys.argv[sys.argv.index("--total") + 1])
        principal = config.HISTORIQUE
        propre = config.BASE_DIR / ("historique_010_shard_%d.json" % shard)
        if not propre.exists() and principal.exists():
            shutil.copy(principal, propre)
        config.HISTORIQUE = propre
    main(shard, total)
