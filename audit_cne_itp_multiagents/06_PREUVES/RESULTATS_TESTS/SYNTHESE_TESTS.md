# SYNTHÈSE DES TESTS ET SONDES (Phase 3)

## 1. Suite ciblée rejouée par le directeur
Commande : `./mon_env/bin/python -m pytest tests/test_st_matrix_v3.py tests/test_st_ged.py tests/test_st_backend_operations.py tests/test_st_space_isolation.py tests/test_post6_administration.py tests/test_st_legal.py tests/test_st_spaces.py tests/test_st_notifications.py tests/test_st_ged_dashboard.py tests/test_phoenix_backup.py tests/test_mobile_ctc_requests.py tests/test_ctc_settings.py -q`
Résultat : **1 failed, 129 passed**, 260 s (`suite_ciblee_phase3.xml`).
Échec unique : `tests/test_post6_administration.py::test_pv_versions_freeze_on_submission_no_auto_approval` — `assert 404 == 400` sur `POST /api/v1/pv/1/sign/` (Forbidden puis Not Found dans les logs). Correspond à la régression D1 : le scoping `MeetingScopedRecords` renvoie 404 avant la validation métier.

## 2. Autres preuves de tests disponibles (exécutées dans l'environnement d'audit)
- `suite_ciblee.xml` : 140 tests, 1 échec (même test PV), 120 s.
- `suite_transversale.xml` : suite transversale (voir fichier).
- `contre_verifications.log` : **10 passed** (sondes de comportement : PII publique, méthodologie après INDUSTRIAL, COMPLETED non compté, ISO SG 403, FEC refus-après-acceptation, renvoi transmissible, etc.).
- `contre_verifications_complement.log` : **5 passed**.
- `contre_verifications_ged.xml`, `contre_verifications_complement.xml` : détails par cas.
- `sondes_audit.py`, `sondes_complementaires.py` : scripts des sondes (assertions du comportement observé, pas des tests de conformité).
- Migrations : `manage.py migrate --check` = 0 (aucune migration manquante) ; sauvegarde préalable privée (voir `LOGS_SANITISES/MIGRATIONS.md`).

## 3. Sondes clés confirmées
| Sonde | Comportement observé | Sévérité consolidée |
|---|---|---|
| `test_public_anonymous_exposes_synthetic_email` | Amendement public lisible anonymement avec PII | P0 |
| `test_public_standard_create_accepts_draft` | Soumission acceptée hors statut PUBLIC_INQUIRY | P2 |
| `test_methodology_accepts_modification_after_industrial` | Examen méthodologie modifiable après INDUSTRIAL | P2 |
| `test_scientist_completed_is_not_completed` | Statut COMPLETED ne clôt pas → dossier bloqué | P2 |
| `test_iso_assignment_to_sg_cannot_be_decided` | `veille_sg` affecté mais décision 403 | P1 |
| FEC refus après acceptation | Transmission possible malgré REJECTED | P1 |
| Renvoi puis transmission | Dossier renvoyé encore transmissible | P1 |

## 4. UI live
- Base de capture isolée préparée (`/tmp/ctc_capture.sqlite3`, comptes fictifs anonymisés).
- Serveur isolé testé (`runserver` répond 302 sur `/ctc/`).
- Captures desktop/mobile pour les 19 rôles disponibles (`06_PREUVES/CAPTURES/`, voir `INDEX.md`).
- **Limite** : aucun script de test navigateur de bout en bout n'a été validé sur la chaîne complète ; `ui.xml` contient 1 erreur (`SynchronousOnlyOperation` issue d'un script externe `/tmp/test_audit_ui.py`), non reproductible depuis la CI. Les captures sont donc **VISIBLE**, pas TESTÉ fonctionnel.

## 5. Ce qui n'a pas été testé
- Chaîne LEGACY complète T0→T7 (aucun test d'intégration).
- Examens ISO/écologique/économique/scientifique/FEC (0 test dédié).
- SIG étape 2 (0 test).
- Enquête publique / `PublicAmendement` (0 test dans `tests/`).
- `check_all_reviews` de bout en bout, `mark_sig_completed`, `CTCTransmitPilotageView`.
- Restauration d'exploitation (seule la restitution de contrôle interne est testée).
- `test_appstore`, `test_reporting`, `test_phoenix*` ne figurent pas dans la suite ciblée.
- Aucune donnée officielle, aucun compte réel, aucune notification réelle utilisés pour les essais.
