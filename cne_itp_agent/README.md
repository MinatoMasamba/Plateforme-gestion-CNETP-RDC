# Agent de diffusion CNE-ITP — Termux

Prépare trois catégories de communication institutionnelle à partir de la copie de la base
(arrêtée au 02/11/2026) et du communiqué n°003 :

1. Bilan hebdomadaire à tous les experts ;
2. Relances individuelles (cas A à D) ;
3. Rapport confidentiel adressé à chaque président de sous-commission (PDF joint).

## Installation (Termux)

```bash
pkg update && pkg install python -y
pip install reportlab python-dotenv
```

(Environnement de développement : les tests ont été exécutés sur Termux/PRoot aarch64,
Python 3.14.)

## Configuration

Les secrets sont dans le fichier `.env` (jamais de secret dans le code, les logs, les
PDF ou le terminal). Variables utilisées par l'agent : `HÔTE_EMAIL`, `PORT_EMAIL`,
`EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `MOT_DE_PASSE_HÔTE_EMAIL`, `DEFAULT_FROM_EMAIL`,
`URL_DU_SITE`.

## Usage

```bash
python main.py preparer            # registre, statistiques, CSV de suivi
python main.py simuler             # PDF + brouillons .eml + récapitulatif (aucun envoi)
python main.py envoyer --autorisation=CNE-ITP-2026   # envoi réel (jeton explicite requis)
```

- MODE PAR DÉFAUT : simulation (dry-run). Aucun e-mail ne part sans `--autorisation`.
- L'historique `historique_envois.json` empêche l'envoi en double d'un message déjà parti.
- Débit : ~1 message / 6 s ; reprises après échec (3 tentatives) ; journalisation sans
  secrets ni contenu des messages (`sorties/logs/operations.log`).

## Sorties

- `sorties/pdf/01_bilan_general_hebdomadaire.pdf` — synthèse institutionnelle (anonymisée).
- `sorties/pdf/rapport_t<0..6>_sc-<code>.pdf` — un PDF nominatif par sous-commission,
  destiné exclusivement au président (pièce jointe du `.eml` correspondant).
- `sorties/pdf/03_rapports_ecarts_base_nominations.pdf` — écarts base ↔ nominations.
- `sorties/pdf/04_apercu_bilans_relances.pdf` — aperçu de relecture des messages.
- `sorties/brouillons/*.eml` — un brouillon par message prévu (HTML + texte + pièce jointe).
- `sorties/csv_suivi/situation_experts.csv` — tableau global des situations (1 ligne / expert).
- `sorties/csv_suivi/audit_registre.json` — chiffres de contrôle.

## Règles de sécurité intégrées

- Une seule adresse identique `ngoiechadrack2@gmail.com` pour deux comptes distincts
  (ids 11, 22) : **exclue des messages personnalisés** jusqu'à vérification.
- L'adresse `rempuru@yaoo.fr` (domaine probablement erroné) : exclue du bilan général et
  des relances, **inclus au seul envoi présidentiel** sur instruction expresse du responsable
  (signalée dans le récapitulatif et dans l'en-tête `X-CNE-ITP-Statut-Adresse`).
- La fiche « MASAMBA . » (`eded@gmail.com`) : considérée comme un compte de test, exclue.
- Précédences SC-GF (Tome 2) et SC-ETR (Tome 4) : président non établi ou adresse absente
  → anomalie signalée ; aucune adresse n'est devinée.
- L'objectif des « 60 heures » est présenté comme objectif de mobilisation et jamais comme
  statistique constatée (`minutes` suivies cumulées : 395,88 min ≈ 6,6 h dans la copie).
- Tous les chiffres renvoient explicitement à « état de la base au 02/11/2026 ».
