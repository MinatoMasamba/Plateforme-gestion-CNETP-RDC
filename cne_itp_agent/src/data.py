"""Lecture et validation des donnees CNE-ITP (copie de la base au 02/11/2026)."""
import csv
import json
import unicodedata
from pathlib import Path

from .import config

DATA_DIR = config.DATA_DIR

# Nouvelle nomenclature en sept tomes (communique n°003)
TOITRES = {
    0: ("SC-SOCLE", "Matériaux et essais / Socle commun"),
    1: ("SC-IT", "Infrastructures de transport"),
    2: ("SC-GF", "Géotechnique et fondations"),
    3: ("SC-OH", "Ouvrages hydrauliques"),
    4: ("SC-ETR", "Réseaux divers, équipements techniques"),
    5: ("SC-ENV", "Environnement, santé et sécurité"),
    6: ("SC-BAT", "Bâtiments courants et spéciaux"),
}
CODE_TO_TOME = {"SOCLE": 0, "IT": 1, "GF": 2, "OH": 3, "ETR": 4, "ENV": 5, "BAT": 6}
ESPACE_TECH = "Réseaux"

# Statuts de profil
PROFIL_COMPLET = "Connecté · fiche complétée"
PROFIL_INCOMPLET = "Connecté · à compléter"
JAMAIS_CONNEC_FICHE_VIDE = "Jamais connecté · fiche vide"
JAMAIS_CONNEC_RENSEIGNEE = "Fiche renseignée · jamais connecté"


def _lire_csv(nom: str):
    p = DATA_DIR / nom
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def charger_experts():
    experts = _lire_csv("experts.csv")
    valide = []
    for e in experts:
        e["cree_le"] = (e.get("date_creation_compte") or "").strip()
        e["derniere_connexion"] = (e.get("derniere_connexion") or "").strip()
        e["email"] = e["email"].strip().lower()
        e["id"] = e["expert_id"].strip()
        e["jamais_connecte"] = e["derniere_connexion"] == ""
        e["profil_incomplet"] = PROFIL_INCOMPLET in e["profil_etat_estime_au_02_11"]
        e["profil_complet"] = PROFIL_COMPLET in e["profil_etat_estime_au_02_11"]
        e["connecte"] = not e["jamais_connecte"]
        e["cv_ok"] = e["cv_depose"].strip().lower() == "oui"
        e["specialites_ok"] = e["specialites_renseignees"].strip().lower() == "oui"
        e["nouveau"] = e["nouveau_depuis_22_10"].strip().lower() == "oui"
        try:
            e["minutes"] = float(e["activite_effective_suivie_minutes"] or 0)
        except ValueError:
            e["minutes"] = 0.0
        try:
            e["sessions"] = int(e["nb_sessions_suivies"] or 0)
        except ValueError:
            e["sessions"] = 0
        cs_annexe = (e.get("sous_commission_annexe_2") or "—").strip()
        cs_annexe = [c.strip() for c in cs_annexe.split(";") if c.strip() and c.strip() != "—"]
        e["codes_annexe2"] = cs_annexe
        cs_base = (e.get("sous_commission_base") or "—").strip()
        cs_base = [c.strip() for c in cs_base.split(";") if c.strip() and c.strip() != "—"]
        e["codes_base"] = cs_base
        e["tome"] = resoudre_tome(cs_annexe, cs_base, e.get("ancienne_structure_ctm_enregistree", ""))
        valide.append(e)
    return valide


def resoudre_tome(codes_annexe, codes_base, ancien_ctm=""):
    tome = None
    for c in codes_annexe:
        c2 = c.strip().upper()
        if c2 in CODE_TO_TOME:
            tome = CODE_TO_TOME[c2]
            break
    if tome is None:
        for c in codes_base:
            c2 = c.strip().upper()
            if c2 in CODE_TO_TOME:
                tome = CODE_TO_TOME[c2]
                break
    if tome is None and ancien_ctm:
        n = normaliser_texte(ancien_ctm)
        mots = {"scolé": 0, "socle": 0, "materiaux": 0, "transport": 1, "infrastructures": 1,
                "geotechnique": 2, "fondations": 2, "hydrauliques": 3, "ouvrages": 3,
                "reseaux": 4, "equipements": 4, "environnement": 5, "batiments": 6}
        for fragment, t in mots.items():
            if fragment in n:
                tome = t
                break
    return tome


def charger_nominations():
    nomins = _lire_csv("nominations.csv")
    for n in nomins:
        n["ids_apparies"] = []
        brut = (n.get("expert_id_apparie") or "").strip()
        for morceau in brut.split(","):
            m = morceau.strip()
            if m and m != "—":
                n["ids_apparies"].append(m)
        n["sans_compte"] = n["statut_traitement"] == "NOM_SANS_COMPTE_IDENTIFIE"
        n["ambigu"] = n["statut_traitement"] == "APPARIEMENT_A_VERIFIER"
        n["tome"] = None
        if n["sous_commission_annexe"] != "SECRÉTARIAT TECHNIQUE":
            n["tome"] = CODE_TO_TOME.get(n["sous_commission_annexe"].upper())
    return nomins


def charger_presidences():
    return _lire_csv("presidences.csv")


def charger_anomalies():
    return _lire_csv("anomalies.csv")


def charger_resume():
    return json.loads((DATA_DIR / "resume.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- normalisation
def _retirer_accents(txt: str) -> str:
    deja = unicodedata.is_normalized("NFC", txt)
    if not deja:
        txt = unicodedata.normalize("NFD", txt)
    return "".join(c for c in txt if unicodedata.category(c) != "Mn")


def normaliser_texte(s: str) -> str:
    s = _retirer_accents(s or "").lower()
    return "".join(c if c.isalnum() else " " for c in s)


def normaliser_nom_pour_comparaison(nom: str) -> str:
    txt = normaliser_texte(nom)
    txt = txt.replace("’", " ").replace("‘", " ").replace("-", " ")
    tokens = [t for t in txt.split() if len(t) > 1]
    # retire particules usuels de tri :
    tokens = [t for t in tokens if t not in {"de", "du", "d", "la", "ler", "wa", "y"}]
    return " ".join(tokens)


def risque_nom_adresse(nom: str, anomalie: str) -> bool:
    if "adresse partagée" in anomalie or "domaine probablement erroné" in anomalie:
        return True
    txt = normaliser_texte(nom)
    if txt in {"masamba", "masamba .", ". masamba"}:
        return True
    return len(txt.replace(" ", "")) <= 3
