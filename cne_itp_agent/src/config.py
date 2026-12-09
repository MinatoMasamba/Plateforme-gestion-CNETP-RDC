"""Configuration chargee depuis .env. Aucun secret ne doit etre affiche ni journalise."""
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SORTIES_DIR = BASE_DIR / "sorties"
PDF_DIR = SORTIES_DIR / "pdf"
BROUILLONS_DIR = SORTIES_DIR / "brouillons"
CSV_DIR = SORTIES_DIR / "csv_suivi"
LOG_DIR = SORTIES_DIR / "logs"
HISTORIQUE = BASE_DIR / "historique_envois.json"
BLOCAGES = DATA_DIR / "adresses_invalides.json"

for d in (PDF_DIR, BROUILLONS_DIR, CSV_DIR, LOG_DIR):
    d.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")

# --- Lecture tolerant : noms francais conserves, alias anglais acceptes ---
def _val(*cles, defaut=""):
    for k in cles:
        v = os.getenv(k)
        if v is not None and v.strip() != "":
            return v.strip()
    return defaut


OUIS = {"oui", "vrai", "true", "1", "o", "y"}
FAUX = {"non", "faux", "false", "0", "n"}


def _bool_txt(v: str) -> bool:
    return v.strip().lower() in OUIS


SMTP_HOST = _val("HÔTE_EMAIL", "HOTE_EMAIL", "SMTP_HOST")
SMTP_PORT_RAW = _val("PORT_EMAIL", "SMTP_PORT", "587")
SMTP_PORT = 587
SMTP_TLS = _bool_txt(_val("EMAIL_USE_TLS", "SMTP_TLS", "Vrai"))
SMTP_USER = _val("EMAIL_HOST_USER", "SMTP_USER")
SMTP_PASSWD = _val("MOT_DE_PASSE_HÔTE_EMAIL", "MOT_DE_PASSE_HOST_EMAIL", "SMTP_PASSWORD").replace(" ", "")
FROM_EMAIL = _val("DEFAULT_FROM_EMAIL", "FROM_EMAIL", SMTP_USER)
SITE_URL = _val("URL_DU_SITE", "SITE_URL")

# WhatsApp Cloud API (optionnel) — repli manuel si absent
WHATSAPP_TOKEN = _val("WHATSAPP_TOKEN", "WHATSAPP_API_TOKEN")
WHATSAPP_PHONE_ID = _val("WHATSAPP_PHONE_ID", "WHATSAPP_PHONE_NUMBER_ID")

EMAIL_CONFIG_OK = bool(SMTP_HOST and SMTP_USER and SMTP_PASSWD)

ENVoyer_EXPRESSIF = "CNE-ITP-2026"   # jeton d'autorisation requis pour l'envoi reel

DEFAUT_TIMEOUT_SMTP = 60
VITESSE_ENVOI_S = 6.0                # ~1 message / 10 s : compatible quotas Gmail
MAX_REPRISES = 3

TIMESTAMP_SOURCE = "02/11/2026"      # date du comportement des donnees (copie de la base)
DATE_GENERATION = "06/11/2026"       # date de generation des messages/pdf
HYPOTHES_60H_FORMULATION = (
    "Nous poursuivons notre mobilisation avec l'objectif de franchir le cap des 60 heures "
    "de participation cumulée."
)


def logging_config(verbose: bool = False) -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(LOG_DIR / "operations.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    return logging.getLogger("cne_itp_agent")
