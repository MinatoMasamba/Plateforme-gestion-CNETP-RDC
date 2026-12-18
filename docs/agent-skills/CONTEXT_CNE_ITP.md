# CONTEXT_CNE_ITP.md — Couche contextuelle de la plateforme

Ce document est une couche contextuelle **séparée des dossiers de compétences** (directive de préservation : aucune compétence n'est modifiée). Il est destiné à être lu par tout agent avec `AGENTS.md`, Graphify, `DESIGN.md`, le code source et la documentation, pour appliquer intelligemment les 120 compétences disponibles.

La source canonique des instructions communes reste `AGENTS.md`. Ce document en résume les éléments opérationnels utiles au routage des compétences.

## 1. Architecture

- Django 6.0.5 + DRF + Channels/Daphne. SQLite par défaut (WAL + IMMEDIATE) ; PostgreSQL via `DB_ENGINE=postgresql`.
- Redis facultatif : sans `CELERY_BROKER_URL`, Celery est eager et Channels utilise une couche en mémoire.
- `apps/<domain>/` : modèles, services métier, migrations. Les `apps/*/views.py` sont des stubs (sauf `dashboard`, `gemini_drafts`) ; les endpoints réels sont dans `api/v1/<domain>/` (routeurs `api/v1/urls.py`).
- `api/v2/` = API Phoenix d'organisation uniquement (pas une v2 de l'API mobile). Flutter utilise `/api/v1/mobile/...`.
- `web/` : package Python hors `INSTALLED_APPS`, routes incluses depuis `config/urls.py`. Templates/static partagés dans `templates/` et `templates/static/`.
- Surfaces : pages publiques/auth `templates/` ; SPA expert `/app/` (`templates/app/app.html`) ; CTC/Pilotage/dashboard `templates/ctc/`, `templates/pilotage/`, `apps/dashboard/` ; clone Flutter `flutter_app/`.
- Aucun build Node. Tailwind au runtime ; `templates/static/` est la source partagée ; ne jamais éditer `staticfiles/` ni le bundle de `web/static/dist/`.
- Phoenix (`apps/governance/phoenix_*`, `web/phoenix_views.py`, `api/v2/`) est distinct du circuit historique `Norme.circuit_version=LEGACY`. Écritures v2 : `mandate` + `revision` ; révision obsolète → 409. Pièces Phoenix dans `.phoenix_documents` (privé), pas `media/`.

## 2. Rôles et permissions

- `AUTH_USER_MODEL=core.User` ; flags `is_expert`, `is_ctc_staff`, `is_minister`, plus les adhésions de gouvernance.
- Auth : session + CSRF pour les pages Django ; JWT pour le mobile. Les POST scriptés exigent `X-CSRFToken` (et `Referer` dans les tests).
- Toujours appliquer les contrôles côté serveur ; ne jamais se fier à l'interface seule.

## 3. Identité visuelle et terminologie

- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens partagés dans `templates/static/css/institutional-ui.css`.
- Langue : textes utilisateur, routes et libellés métier en français.
- Termes à conserver : CTM, WG/GT, SC, CTC, Copil, Phoenix, NCD, JO.

## 4. Conventions de test

- `./mon_env/bin/python -m pytest` (settings `config.settings_test` ; e2e exclu). Test unique ciblé possible.
- Base de test : fichier `/tmp/cnetp_test/test.sqlite3` (créer le répertoire : `mkdir -p /tmp/cnetp_test`).
- E2E : seed puis Daphne sur 8000 ; `pytest tests/e2e -m e2e`. La CI ne lance ni e2e ni Flutter.
- Les réglages de test désactivent email/FCM/Twilio/DeepSeek/Redis/Celery.
- Flutter : `flutter analyze`, `flutter test` (tests mockent Dio) ; Android release exige `android/key.properties` (jamais commité).
- Playwright : ports codés en dur (web 1111/8001, Flutter 8082) ; captures dans `reports/`.

## 5. Sécurité et réseau

- Aucune clé, jeton, identifiant ou document confidentiel ne doit être transmis à un service externe non approuvé.
- Les scripts de compétences qui contactent le réseau (génération d'image `design`, Pexels, `npx shadcn`) ne s'exécutent qu'avec une clé dédiée et sans donnée métier, sur demande explicite.
- Graphify : exclut `.env`, `*.env`, `private/`, `.phoenix_documents/`, `media/`, `db.sqlite3` (voir `.graphifyignore`).
- Intégrité des compétences : `python scripts/verify_skills_integrity.py` (manifeste SHA-256).

## 6. Orchestration des compétences

- Découverte progressive : ne charger que les compétences utiles à la mission.
- Liberté de combinaison : plusieurs compétences complémentaires peuvent être mobilisées ensemble ; un chevauchement n'est pas un conflit.
- Les compétences externes restent génériques ; c'est l'agent qui applique le contexte CNE-ITP ci-dessus.
- Routage : `docs/agent-skills/audit/SKILLS_ROUTING.md` ; carte des complémentarités : `SKILLS_CONFLICTS.md`.
