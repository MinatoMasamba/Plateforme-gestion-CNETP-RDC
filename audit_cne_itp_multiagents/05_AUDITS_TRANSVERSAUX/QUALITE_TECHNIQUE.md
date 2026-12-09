# AUDIT TRANSVERSAL D — QUALITÉ TECHNIQUE

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## Preuves d'exécution disponibles (parsées, non ré-exécutées)
- `06_PREUVES/RESULTATS_TESTS/suite_ciblee.xml` : **140 tests, 1 échec, 0 erreur**, 120 s.
- Échec unique : `test_post6_administration::test_pv_versions_freeze_on_submission_no_auto_approval` — `assert 404 == 400` sur `POST /api/v1/pv/1/sign/`.
- `ui.xml` : **1 erreur** (`SynchronousOnlyOperation`) provenant de `/tmp/test_audit_ui.py`, **hors dépôt** → non reproductible depuis la CI.
- Modules inclus : `test_st_matrix_v3` (24), `test_st_ged` (23), `test_st_backend_operations` (23), `test_st_space_isolation` (17), `test_post6_administration` (10), `test_ctc_supervision` (10), `test_st_legal` (5), `test_st_spaces` (5), `test_st_notifications` (5), `test_st_ged_dashboard` (4), `test_phoenix_backup` (1), `test_mobile_ctc_requests` (6), `test_ctc_settings` (7).
- **Absents de la suite ciblée** : `test_appstore`, `test_ctc_experts_directory`, `test_reporting`, `test_st_ged_reports_module`, `test_st_report_documents`, `test_phoenix`, `test_phoenix_operations`.

## Constats
### D1 — P1 — Régression de test sur la signature des PV
Test attend 400 (réunion non close) mais reçoit **404** : `ProcessusVerbauxViewSet` hérite de `MeetingScopedRecords.get_queryset()` qui restreint aux réunions visibles via `ReunionViewSet` → coordonnateur fraîchement mandaté reçoit « introuvable » avant la validation métier.
Preuve : `suite_ciblee.xml:2-5` ; `tests/test_post6_administration.py:136-152` ; `api/v1/meetings/views.py:774-778,821-847` ; `api/v1/urls.py:92`. TESTÉ (échec).

### D2 — P2 — Deux circuits LEGACY/PHOENIX non cloisonnés au niveau de l'audit
`Norme.circuit_version` sépare LEGACY/PHOENIX, mais le middleware CTC ignore tout non-LEGACY (`ctc_audit.py:52-54`), Phoenix utilise `JournalMigration`. Deux vérités d'audit à réconcilier ; aucun test d'isolation croisée. CODE.

### D3 — P2 — Doublons fonctionnels non testés dans leur distinction
Deux réceptions (STReception vs accusé Pilotage), deux avis juridiques (`LegisticReview` vs `STLegalRequest/Opinion`), deux SIG. Aucun test assertant la non-confusion. CODE/TESTÉ partiel.

### D4 — P1 — SIG éclaté en trois emplacements sans modèle pivot ni test
Étape CTC (`requires_sig`), type de rapport `S-SIG`, sous-rôles `sig_beau/sig_ovd` ; aucun modèle d'examen géospatial ; 0 test `GEOSPATIAL`/SIG. CODE/NON TESTÉ.

### D5 — P1 — Examens spécialisés CTC massivement non testés
`ISOReview`, `EcologicalReview`, `EconomicReview`, `ScheduleReview`, `IndustrialConsultation` : 0 occurrence dans les tests ; seul `LegisticReview` testé. Catalogue `S-*` non couvert. NON TESTÉ.

### D6 — P2 — Incohérence doc/code sur la numérotation des rôles
Docstring « Profil 4 (6 postes) » vs `_NUMERIQUE_SUBS` = 5 (`ctc_views.py:13` vs `:92`) ; doc reconnaît 19/20/24. CODE/DOC.

### D7 — P3 — Composants orphelins maintenus
`ctm_detail_modal.html` non inclus ; `drive` absent de la sidebar logic. CODE/DOC.

### D8 — P3 — Dette diffuse
12 `apps/*/views.py` stubs ; **128** blocs `except Exception` (surtout mobileapp), risque de masquage d'erreurs. CODE.

### D9 — P2 — Trois vocabulaires de codes SC
`st_ged.py:16`, `catalogue.py:7-12`, `phoenix_reference.json` (voir F1). CODE.

## Points positifs
- `makemigrations --check --dry-run` → aucune migration manquante.
- Suite ciblée 139/140 ; modules ST v3 (GED, backend ops, isolation, matrice, légal) réellement couverts.
- Erreur `ui.xml` externe au dépôt.

## Verdict D
**Correcte mais incomplète.** Un échec réel (D1) et une couche d'examens/SIG non testée (D4/D5) constituent le principal risque. Doublons LEGACY/Phoenix, réceptions, avis et SIG partiellement non cloisonnés. Aucun P0.
