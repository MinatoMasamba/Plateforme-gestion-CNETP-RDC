# Anomalies critiques P0 — état et corrections

Source : Rapport d'audit fonctionnel du 28/11/2026, section « Risques critiques confirmés ».

## P0-1 — Sécurité documentaire

**Constat audit** : `documents-bridge` en `AllowAny`, `/api/v1/documents/` expose tous
les fichiers, `/media/` servi sans contrôle.

**Vérification code (30/11)** : confirmé.
- `api/v1/documents/bridge_views.py` : `DocumentsAPIView` et `CollaboratorsAPIView` en `AllowAny`.
- `api/v1/documents/views.py` : `DocumentFileViewSet` (IsAuthenticated) renvoyait **tous** les documents.
- `config/urls.py` : `/media/documents/...` contrôlé, mais `/media/` générique servi par `static.serve`.
- `deploy/nginx.conf` : `/media/` servi en direct.

**Corrections appliquées** :
- `apps/documents/services.py` : filtre de visibilité partagé (`visible_documents_for`).
- `documents-bridge` et `collaborators` : `AllowAny` → `IsAuthenticated`, listes filtrées.
- `DocumentFileViewSet` : queryset filtré (public + propres dépôts ; staff/console = tout).
- `intelligence_document_media` : authentification **obligatoire** pour tout document (même public).
- `deploy/nginx.conf` : `/media/documents/` proxifié vers Django.
- Téléchargement document dédié authentifié + suivi `DocumentDownloadEvent`.

**Tests** : `apps/documents/test_api_confidentiality.py`, `apps/dashboard/test_downloads.py` — **16 passed**.

**Statut** : `CORRIGÉ (périmètre documents)`. Reste à traiter : politique générale de `/media/`
pour les autres uploads (avatars, icônes App Store) — non sensibles mais à documenter ;
et migration éventuelle des documents vers un stockage privé hors `MEDIA_ROOT`.

## P0-2 — Adhésion expert (CTM non sauvegardé)

**Constat audit** : le CTM saisi à l'inscription n'est pas sauvegardé ; candidatures PENDING sans CTM, invisibles.

**Statut** : `NON CORRIGÉ`. À reproduire et corriger (Phase 2).

## P0-3 — Chaîne vote / PV

**Constat audit** : un vote de réunion ne modifie jamais le statut de la norme ; le PDF de PV officiel est du code mort.

**Statut** : `NON CORRIGÉ`. À reproduire et corriger (Phase 2).

## P0-4 — Stubs trompeurs

**Constat audit** : « Pièces jointes » de l'éditeur et « Télécharger » du Drive sont des `alert()`.

**Statut** : `NON CORRIGÉ`. À corriger (Phase 2/4).

---

Note : les 4 P0 / 17 P1 / 35 P2 de l'audit général du 23/11 ne sont pas vérifiables
(rapport non fourni) et ne sont donc pas repris ici comme état courant.
