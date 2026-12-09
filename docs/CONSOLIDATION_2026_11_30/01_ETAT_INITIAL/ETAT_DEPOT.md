# État du dépôt Git

- Branche de travail : `feature/consolidation-post-atelier-2026-11-30`.
- Branche de base : `main`, commit `4f8a7986` (feat(agent)…), aligné avec `origin/main`.
- Un commit antérieur de la mission a poussé `cne_itp_agent/` (commit `4f8a7986`).
- Le venv `mon_env/` est suivi par erreur (~19 457 fichiers) malgré `.gitignore` ;
  il faut le retirer du suivi dans une tâche dédiée (ne pas committer de `.pyc`).
- Base de développement `db.sqlite3` présente mais ignorée par Git (correct).

## Modifications de cette passe (non encore commitées)

- `apps/documents/services.py` (nouveau) : visibilité documentaire.
- `apps/documents/models.py` : `DocumentDownloadEvent`.
- `apps/documents/migrations/0004_documentdownloadevent.py`.
- `apps/documents/views.py` : téléchargement authentifié + traçage.
- `api/v1/documents/bridge_views.py`, `api/v1/documents/views.py` : confidentialité.
- `apps/dashboard/views.py` : `/media/documents/` authentifié.
- `apps/dashboard/console_views.py`, `console_urls.py`, templates `console/*` : centre de téléchargement.
- `web/urls.py` : route `documents/telecharger/<id>/`.
- `deploy/nginx.conf` : `/media/documents/` via Django.
- Tests : `apps/documents/test_api_confidentiality.py`, `apps/dashboard/test_downloads.py`.
- Documentation : `docs/CONSOLIDATION_2026_11_30/`.

## Contraintes

`git status` complet est très lent à cause de `mon_env/` (milliers de fichiers).
Utiliser des chemins explicites pour éviter les scans complets.
