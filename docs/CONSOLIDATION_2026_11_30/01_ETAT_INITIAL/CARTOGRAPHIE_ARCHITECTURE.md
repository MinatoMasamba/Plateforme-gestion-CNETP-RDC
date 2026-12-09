# Cartographie de l'architecture (état initial vérifié)

## Pile technique

- Django 6.0.5, Python 3.12.16 (exécution), base de développement SQLite (`db.sqlite3`), PostgreSQL possible via `DB_ENGINE`.
- REST : Django REST Framework (`/api/v1/`, `/api/v2/`), JWT + session.
- Celery/Redis optionnels ; désactivés par `config.settings_test`.
- Front : templates Django `web/` + composants JS ; application mobile `flutter_app/`.

## Arborescence principale

```text
apps/        applications métier Django
api/v1/      API REST (norms, documents, experts, mobile, meetings, public, ...)
api/v2/      API organisation / Phoenix
web/         vues web (CTC, Phoenix, pilotage, appstore, expert, ...)
config/      settings, urls, settings_test
templates/   gabarits (ctc, pilotage, appstore, emails, static)
flutter_app/ application mobile Flutter
deploy/      nginx, docker
tests/       tests transversaux
docs/        documentation et audits
```

## Applications métier (`apps/`)

`amendments, appstore, core, dashboard, documents, experts, gemini_drafts,
governance, ia_agent, meetings, messaging, mobileapp, norms, payments, public,
reporting, validation`.

## Points d'entrée remarquables

- Console d'administration : `/dashboard/administration/` (`apps.dashboard.console_urls`, namespace `console`).
- Admin Django : `/admin/`.
- App Store : `/app-store/` (`web/appstore_views.py`), binaires en stockage privé (`apps/appstore/storage.py`).
- Documents : `apps/documents/` (modèle `DocumentFile`), API `api/v1/documents/`.
- Deux circuits métier coexistent : LEGACY (`apps/norms`, espace `/app/`) et Phoenix (`apps/governance/phoenix_*`, API v2).

## Configuration média (constat de sécurité)

- `config/urls.py` sert `/media/documents/<path>` via `intelligence_document_media` (contrôle d'accès), puis `/media/` via `django.views.static.serve`.
- `deploy/nginx.conf` servait auparavant `/media/` en direct (contournement du contrôle) — corrigé : `/media/documents/` est proxifié vers Django.

## Environnement d'exécution (contraintes réelles)

- Environnement Termux/PRoot aarch64. Le venv `mon_env` a été construit pour x86_64 : ses extensions C sont incompatibles.
- Exécution validée avec Python 3.12.16 (uv) + `PYTHONPATH=mon_env/lib/python3.12/site-packages` + `/tmp/pyextra` (psycopg2-binary, Pillow aarch64).
- Serveur de production : **non accessible** depuis cet environnement. Aucune comparaison commit serveur/dépôt n'a donc pu être faite.
