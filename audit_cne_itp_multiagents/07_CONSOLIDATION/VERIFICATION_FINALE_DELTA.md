# VÉRIFICATION FINALE — Ré-audit du delta (post-23/11)

Date : 26/11/2026. Objectif : confirmer que les modifications effectuées depuis le snapshot audité (`e610a29d`) répondent aux constats d'audit, et relever l'état résiduel.

## 1. Méthode
- `manage.py check` + `makemigrations --check --dry-run`.
- Rejeu de la suite cœur (ST + réception + GED + backup + mobile).
- Lecture statique des diffs (code-level) des fichiers modifiés/nouveaux.
- Tentative de rejeu des suites `test_payments_exports` / `test_institutional_dispatch` (bloquée, voir §4).

## 2. Résultats d'exécution
- **`manage.py check`** : aucune erreur.
- **`makemigrations --check`** : aucune migration manquante.
- **Suite cœur** : `tests/test_post6_administration.py apps/public/tests.py tests/test_phoenix_backup.py tests/test_ctc_settings.py tests/test_st_ged.py tests/test_st_matrix_v3.py tests/test_mobile_ctc_requests.py` → **72 passed** (281 s). Le test PV `test_pv_versions_freeze_on_submission_no_auto_approval` (ex-échec `404==400`, anomalie C-D1) est **désormais vert**.

## 3. Correctifs confirmés en lecture du code (delta → constat)

| Constat audité | État | Preuve du correctif |
|---|---|---|
| **C-P0-01** PII amendements publics | **Corrigé** | `api/v1/public/views.py` : `get_permissions` → `[IsAuthenticated, CanReviewPublicInquiry]` (vraie coordination, plus `is_ctc_staff` seul) ; `reviewed_by` en lecture seule ; fenêtre d'enquête validée (`validate_inquiry_norme`) |
| **C-P1-11** `IsCTCCoordinator` trop large | **Corrigé** | `CanReviewPublicInquiry` via `coordinator_context` (`ctc_workflow.py`) |
| **C-P2-02** `code_lookup`/`code_check` non périmétrés | **Corrigé** | `api/v1/st_ged_views.py` gate par `service.processes(user)` + réponse `restricted` |
| **C-P0-03** examens sans interface | **Corrigé** | `ctc_review_panel.py::panel_for` câblé `ctc_views.py:1613` → `review_workspace.html` inclus dans `norme_read.html` (lecteur du dossier) |
| **C-P1-01/02/03 + C-P0-02** double chemin / états périmés / transmission | **Corrigé** | `ctc_workflow.py` (unifié) utilisé : `initialize_reviews` (152), `ensure_review_phase` (1146,1239,1294), `transmit_to_pilotage` (1326), `validate_intake` (1435,1522) ; `models.check_all_reviews` recalcule `all_reviews_completed` ; `mark_signed_out` garde `status != PILOTAGE_REVIEW` |
| **C-P1-13** `set_step` saut d'étapes | **Corrigé** | `api/v1/validation/views.py` : `set_step` refuse les phases hors `(2,3,5)` → `PermissionDenied` « décision institutionnelle dédiée » |
| **C-P2-03** `LegisticReview` lecture élargie / rôle légiste | **Corrigé** | `validation/views.py` : `PermissionDenied` « réservé au juriste/légiste habilité », « coordonnateurs habilités » |
| **C-P2-20/21/22** GAF financier fictif | **Corrigé (UI)** | `financial_module.html` : formulaire réel (référence/objet/montant/devise/source), écriture+confirmation pôle 3, message « aucun montant de démonstration » ; `finance-workspace.{css,js}` présents |
| **C-P2-23** communication placeholder | **Corrigé** | `communication_workspace.html` inclus `app.html:211` |
| **C-P1-14/15** restauration/déploiement | **À confirmer** | `phoenix_backup.py` (+258 lignes) : restauration étendue ; tests `test_phoenix_backup.py` verts |
| **C-D1** test PV | **Corrigé** | 72 passed (voir §2) |

## 4. Limites / points à re-confirmer hors sandbox
- Les suites `test_payments_exports` et `test_institutional_dispatch` **ne s'exécutent pas dans cet environnement** (blocage au setup de la base de test, contention SQLite après lancements parallèles). Elles passaient le 23/11.
- Les 3 échecs transversaux du 23/11 semblent résolus :
  - `test_report_permissions_and_ctc_entry_point` → le template `STReportTemplate(system_code='activity')` est **désormais seedé** (`migrations/0038_st_report_templates.py:7,12`).
  - 2 tests communiqué officiel → le manifest `communiquer/communique_003_manifest.json` est **désormais présent** (reste un aspect de répertoire runtime `/tmp/...` à confirmer).
- À rejouer en CI / hors sandbox : `test_payments_exports`, `test_institutional_dispatch`, `test_phoenix_operations` (suite transversale complète).

## 5. Conclusion
La plateforme a été **substantiellement corrigée depuis l'audit** : les P0 (PII, transmission, interfaces d'examen) et une grande partie des P1 (permissions, workflow unifié, set_step, légistique, GAF, communication) sont traités en code. Le verdict doit être **remonté**, sous réserve d'une exécution complète de la suite (ciblée + transversale) hors sandbox pour confirmer l'absence de régression (notamment `test_payments_exports`/`test_institutional_dispatch`).

Recommandation immédiate : rejouer la suite transversale complète dans un environnement non contraint et mettre à jour `ANOMALIES_CONSOLIDEES.md` (statuts « corrigé ») + `RAPPORT_GENERAL_AUDIT_CNE_ITP.md` (nouveau verdict) sur cette base.
