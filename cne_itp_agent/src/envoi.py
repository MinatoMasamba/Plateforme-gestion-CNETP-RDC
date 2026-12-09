# -*- coding: utf-8 -*-
"""Expedition SMTP avec jeton d'autorisation, debit progressif, reprises et anti-doublons.

Toute adresse reconnue inexistante (refus permanent SMTP) est bloquée définitivement :
elle est exclue des envois suivants et le message est basculé vers la file WhatsApp.
"""
import email
import json
import smtplib
import ssl
import time

from . import config, whatsapp

# Motifs de refus permanent signifiant « adresse inexistante »
_MOTIFS_INVALIDE = (
    "user unknown", "unknown user", "does not exist", "no such user", "no such recipient",
    "mailbox unavailable", "recipient address rejected", "invalid recipient", "invalid address",
    "address rejected", "5.1.1", "5.1.3", "5.1.6", "5.5.1",
)


def _lire_robuste(chemin, essais=8):
    derniere = None
    for i in range(essais):
        try:
            return chemin.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except OSError as err:
            derniere = err
            time.sleep(1.0 + i)
    raise derniere


def charger_historique():
    texte = _lire_robuste(config.HISTORIQUE)
    if texte:
        try:
            return json.loads(texte)
        except json.JSONDecodeError:
            pass
    return {"envois": {}}


def _ecrire_robuste(chemin, texte, essais=8):
    """Ecriture resistante aux EACCES transitoires du systeme de fichiers."""
    derniere = None
    for i in range(essais):
        try:
            chemin.write_text(texte, encoding="utf-8")
            return
        except OSError as err:
            derniere = err
            time.sleep(1.0 + i)
    raise derniere


def sauver_historique(h):
    _ecrire_robuste(config.HISTORIQUE, json.dumps(h, ensure_ascii=False, indent=1))


def charger_blocages():
    texte = _lire_robuste(config.BLOCAGES)
    if texte:
        try:
            return json.loads(texte)
        except json.JSONDecodeError:
            pass
    return {"invalides": {}}


def sauver_blocages(b):
    _ecrire_robuste(config.BLOCAGES, json.dumps(b, ensure_ascii=False, indent=1))


def est_bloquee(b, adresse):
    return adresse.strip().lower() in b["invalides"]


def bloquer(b, adresse, motif, categorie=""):
    cle = adresse.strip().lower()
    b["invalides"][cle] = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "motif": str(motif)[:200],
        "categorie": categorie,
    }
    sauver_blocages(b)


def _est_invalide(err) -> bool:
    """Vrai si l'erreur SMTP signifie que l'adresse destinataire n'existe pas."""
    if isinstance(err, smtplib.SMTPRecipientsRefused):
        for code, reponse in err.recipients.values():
            txt = reponse.decode("utf-8", "replace").lower() if isinstance(reponse, bytes) else str(reponse).lower()
            if code in (550, 551, 553) and ("5.1." in txt or any(m in txt for m in _MOTIFS_INVALIDE)):
                return True
            if code == 550 and any(m in txt for m in ("user unknown", "does not exist", "no such user")):
                return True
    txt = str(err).lower()
    return any(m in txt for m in _MOTIFS_INVALIDE)


def _texte_eml(chemin=None, donnees=None):
    try:
        brut = donnees if donnees is not None else open(chemin, "rb").read()
        msg = email.message_from_bytes(brut)
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                return part.get_payload(decode=True).decode("utf-8", "replace")
    except (OSError, ValueError):
        pass
    return ""


def _contenu(m):
    if m.get("contenu"):
        return m["contenu"]
    return open(m["eml_path"], "rb").read()


def _basculer_whatsapp(m, b, motif):
    texte = _texte_eml(m.get("eml_path"), m.get("contenu"))
    entree = whatsapp.enfiler("", m["adresse"], texte, motif=motif)
    b.setdefault("whatsapp", {})[m["adresse"].lower()] = entree.get("statut", "")
    sauver_blocages(b)
    return entree


def cle_message(categorie, adresse, suffixe=""):
    return "%s|%s|%s" % (categorie, adresse.lower(), suffixe)


def deja_envoye(h, cle, heures_validite=60):
    entree = h["envois"].get(cle)
    if not entree:
        return False
    if entree == "envoye" or entree.startswith("invalide:"):
        return True  # succes definitif ou adresse inexistante : on ne renvoie pas
    return False  # echec transitoire : on retente


def _connexion():
    ctx = ssl.create_default_context()
    serveur = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=config.DEFAUT_TIMEOUT_SMTP)
    if config.SMTP_TLS:
        serveur.starttls(context=ctx)
    serveur.login(config.SMTP_USER, config.SMTP_PASSWD)
    return serveur


def envoyer_tous(messages, categories="tous", reporter=None):
    """messages : liste de dicts {"categorie": str, "eml_path": str, "adresse": str}

    reporter(categorie, adresse, etat) -> None
    """
    h = charger_historique()
    b = charger_blocages()
    results = {"envoyes": 0, "ignores": 0, "invalides": 0, "echecs": []}
    serveur = None
    try:
        for m in messages:
            if categories != "tous" and m["categorie"] != categories:
                continue
            cle = m.get("cle") or cle_message(m["categorie"], m["adresse"], m.get("suffixe", ""))
            if deja_envoye(h, cle):
                results["ignores"] += 1
                if reporter:
                    reporter(m["categorie"], m["adresse"], "ignore (deja envoye)")
                continue
            if est_bloquee(b, m["adresse"]):
                _basculer_whatsapp(m, b, "adresse déjà signalée inexistante")
                results["ignores"] += 1
                if reporter:
                    reporter(m["categorie"], m["adresse"], "ignore (adresse invalide -> WhatsApp)")
                continue
            contenu = _contenu(m)
            for tentative in range(config.MAX_REPRISES):
                try:
                    if serveur is None:
                        serveur = _connexion()
                    serveur.sendmail(config.FROM_EMAIL, [m["adresse"]], contenu)
                    results["envoyes"] += 1
                    h["envois"][cle] = "envoye"
                    if reporter:
                        reporter(m["categorie"], m["adresse"], "OK")
                    time.sleep(config.VITESSE_ENVOI_S)
                    break
                except smtplib.SMTPException as err:
                    try:
                        serveur.quit()
                    except Exception:
                        pass
                    serveur = None
                    if _est_invalide(err):
                        results["invalides"] += 1
                        h["envois"][cle] = "invalide:" + str(err)[:120]
                        bloquer(b, m["adresse"], err, m["categorie"])
                        _basculer_whatsapp(m, b, "adresse inexistante : " + str(err))
                        if reporter:
                            reporter(m["categorie"], m["adresse"], "INVALIDE -> WhatsApp")
                        break
                    if tentative == config.MAX_REPRISES - 1:
                        results["echecs"].append({"adresse": m["adresse"], "categorie": m["categorie"],
                                                  "erreur": str(err)[:200]})
                        h["envois"][cle] = "echec:" + str(err)[:120]
                        if reporter:
                            reporter(m["categorie"], m["adresse"], "ECHEC")
                        continue
                    time.sleep(20)
                except Exception as err:
                    results["echecs"].append({"adresse": m["adresse"], "categorie": m["categorie"],
                                              "erreur": str(err)[:200]})
                    h["envois"][cle] = "echec:" + str(err)[:120]
                    if reporter:
                        reporter(m["categorie"], m["adresse"], "ECHEC")
                    break
                time.sleep(config.VITESSE_ENVOI_S)
            sauver_historique(h)
            time.sleep(config.VITESSE_ENVOI_S)
    finally:
        if serveur is not None:
            try:
                serveur.quit()
            except Exception:
                pass
    sauver_historique(h)
    return results
