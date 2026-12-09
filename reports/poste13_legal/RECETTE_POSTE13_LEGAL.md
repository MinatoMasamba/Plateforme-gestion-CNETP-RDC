# Recette — Avis juridiques (postes 13 et 14)

Date : 1er novembre 2026. Copie SQLite isolée `/tmp/legal_recette.sqlite3` ; aucun envoi réel, aucune donnée officielle.

## Parcours vérifié

1. Le co-chef `ST-V3-13` ouvre `/ctc/#legal`, consulte la file et la fiche liée à un dossier normatif réceptionné (pièces PROJECT, VOTE, REPORT et document GED).
2. Il rédige un avis motivé avec recommandation « Favorable avec réserves » et le transmet. La demande passe « En cours » ; l’avis est `SUBMITTED` et attend la confirmation de l’autre co-chef.
3. Il enregistre une seconde demande depuis le formulaire : référence `AJ-2026-…`, demandeur et référence reçue conservés.
4. Le co-chef `ST-V3-14` ouvre « Avis à confirmer », contrôle l’avis et le confirme avec commentaire. L’avis passe `CONFIRMED`, la demande « Répondue ».
5. Le co-chef `ST-V3-13` constate la confirmation, puis clôture la demande (« Clôturée »).
6. Les pièces de réception et le document GED sont téléchargés via l’API avec la session du poste : HTTP 200.
7. Desktop 1440 px, tablette 1024 px et mobile 390 px : aucun débordement horizontal, aucune erreur JavaScript.

L’auto-confirmation est refusée par le service (contrôle indépendant) ; le retour pour correction repasse la demande « En cours » (couvert par `tests/test_st_legal.py`).

## Résultats techniques

- `tests/test_st_legal.py` : **5 réussis** (provenance et permissions, confirmation par l’autre co-chef et trace dossier, retour/correction, API et pièces privées, clôture/statistiques/journal).
- Journal d’audit de la copie : 7 événements `ctc_legal` — 2 ouvertures de demande, 1 transmission d’avis tracée à la fois sur `governance.STLegalRequest` et `governance.CTCProcessus`, 1 confirmation tracée sur les deux objets, 1 clôture.
- `manage.py check`, `makemigrations --check --dry-run`, `ruff check .`, `node --check` : sans erreur.
- Preuves : `reports/poste13_legal/recette.json`, `recette.log`, captures `demandes_*`, `avis_transmis_desktop.png`, `avis_a_confirmer_desktop.png`, `avis_confirme_desktop.png`, `confirmation_constatee_desktop.png`, `statistiques_*`, `journal_desktop.png`.

## Limites

- Aucune notification externe (e-mail/FCM) n’est déclenchée ni revendiquée.
- Les mandats et utilisateurs de recette sont fictifs et isolés ; leur existence ne vaut pas nomination officielle en production.
- Le dossier et les pièces sont ceux de la copie de recette ; aucun texte juridique externe n’est importé.
- Le module traite la réception, la rédaction, le double contrôle, le versement au dossier et la clôture. Il ne remplace pas une décision normative ni un avis signé hors plateforme.

## Accès

- Interface : `/ctc/#legal` pour `ST-V3-13` et `ST-V3-14` (même écran, file partagée).
- API : `/api/v1/st/legal/` (demandes, avis, décision, clôture, pièces, historique).
- Code : `apps/governance/st_legal.py`, `apps/governance/st_legal_models.py`, `api/v1/st_legal_views.py`, `templates/ctc/app/components/legal_view.html`, `templates/static/js/legal-workspace.js`.
