# CHANGELOG — Consolidation post-atelier 2026-11-30

## [En cours] Branche feature/consolidation-post-atelier-2026-11-30

### Sécurité — P0-1 documents
- `fix(security): filtrer la visibilité des documents dans l'API`
  - `apps/documents/services.py` : `visible_documents_for(user)`.
  - `documents-bridge` et `collaborators` : `AllowAny` → `IsAuthenticated`.
  - `DocumentFileViewSet` : queryset filtré par permissions.
- `fix(security): exiger l'authentification pour les documents et leurs médias`
  - vue `download_document` (login obligatoire + permission).
  - `/media/documents/...` : auth obligatoire même pour un document public.
  - `deploy/nginx.conf` : `/media/documents/` proxifié vers Django.

### Fonctionnalité — Centre de téléchargement (console)
- `feat(console): centre de téléchargement applications + documents`
  - Page `/dashboard/administration/telechargements/`.
  - KPI totaux + volume 30 jours + utilisateurs distincts.
  - Nombre de téléchargements par application et par document.
  - Historique « Qui a téléchargé ? » (utilisateur, élément, date, IP).
  - Nouveau modèle `DocumentDownloadEvent` + migration `0004`.

### Tests
- `test(security): confidentialité API documents` — 5 tests.
- `test(console): téléchargements authentifiés et traçage` — 8 tests.
- Résultat : `manage.py check` OK ; **16 passed, 7 subtests**.

### Documentation
- Création de `docs/CONSOLIDATION_2026_11_30/` : sources, état initial,
  matrice fonctionnelle, anomalies P0.
