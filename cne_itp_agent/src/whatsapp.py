# -*- coding: utf-8 -*-
"""File WhatsApp de secours pour les adresses e-mail invalides.

Deux modes :
- automatique : si WHATSAPP_TOKEN et WHATSAPP_PHONE_ID sont définis dans .env,
  envoi via WhatsApp Cloud API (Graph) pour les entrées disposant d'un numéro ;
- manuel : sinon, génération d'un lien wa.me cliquable, conservé dans la file.
"""
import argparse
import json
import re
import unicodedata
from datetime import datetime
from urllib.parse import quote

import requests

from . import config

FILE = config.SORTIES_DIR / "whatsapp" / "file_whatsapp.json"
FILE.parent.mkdir(parents=True, exist_ok=True)


def _charger():
    if FILE.exists():
        try:
            return json.loads(FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"entrees": []}


def _sauver(d):
    FILE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def normaliser_numero(tel: str) -> str:
    """Numéro RDC au format international (+243XXXXXXXXX). Lève ValueError si invalide."""
    n = re.sub(r"\D", "", str(tel or ""))
    if not n:
        raise ValueError("numéro vide")
    if n.startswith("00"):
        n = n[2:]
    if len(n) == 10 and n.startswith("0"):
        n = "243" + n[1:]
    elif len(n) == 9:
        n = "243" + n
    if not re.fullmatch(r"243\d{9}", n):
        raise ValueError("numéro RDC invalide : %s" % tel)
    return "+" + n


def lien_wa_me(telephone: str, texte: str) -> str:
    num = normaliser_numero(telephone).lstrip("+")
    return "https://wa.me/%s?text=%s" % (num, quote(texte, safe=""))


def enfiler(nom: str, adresse: str, texte: str, motif: str = "", telephone: str = ""):
    """Ajoute (ou met à jour) une entrée WhatsApp pour une adresse e-mail invalide."""
    d = _charger()
    try:
        tel = normaliser_numero(telephone)
        erreur = ""
    except ValueError as err:
        tel, erreur = "", str(err)
    for e in d["entrees"]:
        if e["email"].lower() == adresse.lower() and e.get("message") == texte:
            if not e.get("telephone") and tel:
                e["telephone"] = tel
                e["lien"] = lien_wa_me(tel, texte)
                e["statut"] = "en_attente"
                e["erreur"] = ""
                _sauver(d)
            return e
    entree = {
        "nom": nom or "",
        "email": adresse,
        "telephone": tel,
        "saisie_telephone": telephone or "",
        "motif": motif[:160],
        "message": texte,
        "lien": lien_wa_me(tel, texte) if tel else "",
        "statut": "en_attente" if tel else "a_envoyer_manuellement",
        "cree_le": datetime.now().isoformat(timespec="seconds"),
        "envoye_le": "",
        "erreur": erreur,
    }
    d["entrees"].append(entree)
    _sauver(d)
    return entree


def definir_numero(adresse: str, telephone: str):
    d = _charger()
    try:
        tel = normaliser_numero(telephone)
    except ValueError as err:
        return {"erreur": str(err)}
    trouve = None
    for e in d["entrees"]:
        if e["email"].lower() == adresse.lower():
            e["telephone"] = tel
            e["saisie_telephone"] = telephone
            e["lien"] = lien_wa_me(tel, e["message"])
            e["statut"] = "en_attente"
            e["erreur"] = ""
            trouve = e
    if trouve:
        _sauver(d)
    return trouve


def _api_prete() -> bool:
    return bool(config.WHATSAPP_TOKEN and config.WHATSAPP_PHONE_ID)


def _envoyer_api(entree) -> tuple:
    url = "https://graph.facebook.com/v21.0/%s/messages" % config.WHATSAPP_PHONE_ID
    corps = {
        "messaging_product": "whatsapp",
        "to": normaliser_numero(entree["telephone"]).lstrip("+"),
        "type": "text",
        "text": {"body": entree["message"]},
    }
    r = requests.post(url, json=corps, timeout=60,
                      headers={"Authorization": "Bearer %s" % config.WHATSAPP_TOKEN})
    if r.status_code // 100 == 2:
        return True, ""
    return False, "HTTP %s: %s" % (r.status_code, r.text[:160])


def envoyer_file(limite: int = 0) -> dict:
    d = _charger()
    res = {"envoyes": 0, "echecs": 0, "sans_numero": 0, "api": _api_prete()}
    for e in d["entrees"]:
        if e["statut"] not in ("en_attente", "echec"):
            continue
        if not e.get("telephone"):
            res["sans_numero"] += 1
            continue
        if limite and res["envoyes"] >= limite:
            break
        if not res["api"]:
            e["statut"] = "a_envoyer_manuellement"
            continue
        ok, err = _envoyer_api(e)
        if ok:
            e["statut"] = "envoye"
            e["envoye_le"] = datetime.now().isoformat(timespec="seconds")
            res["envoyes"] += 1
        else:
            e["statut"] = "echec"
            e["erreur"] = err
            res["echecs"] += 1
    _sauver(d)
    return res


def resume() -> dict:
    d = _charger()
    stats = {}
    for e in d["entrees"]:
        stats[e["statut"]] = stats.get(e["statut"], 0) + 1
    return {"total": len(d["entrees"]), "par_statut": stats}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="File WhatsApp (adresses e-mail invalides)")
    ap.add_argument("--liste", action="store_true", help="afficher la file")
    ap.add_argument("--envoyer", action="store_true", help="envoyer via l'API si configurée")
    ap.add_argument("--numero", nargs=2, metavar=("EMAIL", "TEL"), help="renseigner un numéro")
    a = ap.parse_args()
    if a.numero:
        print(definir_numero(*a.numero))
    if a.envoyer:
        print(envoyer_file())
    if a.liste or not (a.numero or a.envoyer):
        d = _charger()
        print(json.dumps(resume(), ensure_ascii=False))
        for e in d["entrees"]:
            print("- %s | %s | %s | %s" % (e["email"], e["telephone"] or "numéro inconnu",
                                          e["statut"], e["lien"][:70] if e["lien"] else ""))
