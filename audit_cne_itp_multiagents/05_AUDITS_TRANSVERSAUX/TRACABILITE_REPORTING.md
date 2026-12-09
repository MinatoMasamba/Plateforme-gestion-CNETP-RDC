# AUDIT TRANSVERSAL E — TRAÇABILITÉ ET REPORTING

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## Constats
### E1 — P1 — Incohérence de vocabulaire des `scope` : l'audit croisé A.9 est silencieusement vide sur données réelles
Producteurs écrivent `changes.scope ∈ {'ctc','ctm','ctc_legal'}` (`ctc_audit.py:74`, `st_ged.py:81`, `st_admin.py:39`, `st_legal.py:45,55`) ; `AUDIT_SCOPES`/`audit_scope_for()` renvoient `{'st','st_pole','system'}` (`st_spaces.py:134-140,257-274`). `build_traceability` filtre sur ces scopes `st*` jamais écrits (`web/ctc_experts.py:183-190`). Le test passe car il fabrique des `AuditLog` `scope='st'/'st_pole'` (`test_st_matrix_v3.py:54-57`). CODE + TESTÉ (synthétique) → à corriger.

### E2 — P1 — Avis juridiques invisibles dans la traçabilité générale
`STLegalOpinion` journalisé `scope='ctc_legal'`, exclu du journal général (`['ctc','ctm']`) et des scopes A.9 (`st*`). Consultable seulement par l'endpoint légal dédié. Preuve : `st_legal.py:45,55` ; `ctc_experts.py:170` ; `api/v1/st_legal_views.py:152`. CODE.

### E3 — P2 — Journalisation du mandat/poste hétérogène
`JournalMigration` porte `mandate/actor/actor_role` (ST ops, rapports, diffusions, Phoenix). Les `AuditLog` ST (GED, réception, légal) n'enregistrent ni mandat ni poste ; `ctc_audit` ne renseigne `actor_role` que si un `CTCMembership` actif existe, or la bascule v3 désactive les adhésions → rôle vide. Preuve : `st_operations.py:228-230`, `st_reports.py:78-80`, `dispatch_services.py:186-190` ; `st_ged.py:79-82`, `st_admin.py:37-39`, `st_legal.py:41-57` ; `ctc_audit.py:84-85` ; `st_operations.py:50-54`. CODE.

### E4 — P2 — Votes non journalisés
Vote de réunion = `update_or_create` sans AuditLog/JournalMigration ; changement de vote écrase l'historique (`api/v1/meetings/views.py:372-380` ; aucun signal `ReunionVote`). CODE/NON TESTÉ.

### E5 — P2 — Deux journaux non unifiés
`JournalMigration` (Phoenix + ST) et `AuditLog` (LEGACY + ST partiel) distincts ; aucune vue unifiée hors `build_traceability` qui ne lit `JournalMigration` que si mandat ST. Preuve : `ctc_experts.py:170-207` ; `st_permissions.py:60-76` ; `phoenix_models.py:570-591`. CODE.

### E6 — P2 — Rapports par rôle présents, `S-*` non amorcés, non testés
`visible_reports` borne par mandat/pôle (`st_reports.py:13-25`) ; `reporting` exige `HabilitationAction` + `ReportTypePermission`. Aucune migration/seed ne crée de `ReportTypePermission` pour les `S-*` ; accès non testé. CODE/NON TESTÉ.

## Points positifs
- Transmissions/décisions Phoenix : `JournalMigration` avec `mandate`, immuable (`phoenix_workflow.py:231` ; `phoenix_models.py:588-591`).
- Versions de rapports ST : `STReportVersion` porte `mandate` (`st_reports.py:69-72`).
- Confirmations ST à double regard tracées (`ST_CONFIRM`, `mandate`) (`st_operations.py:203-230`).
- `supervision_views` cohérent avec les producteurs (`['ctc','ctm']`) mais exclut `ctc_legal`.

## Verdict E
**Traçabilité partielle.** Sérieuse côté ST/Phoenix (mandat, immuabilité, double validation), mais fragmentée en deux journaux, et surtout le contrôle croisé A.9 est **non fonctionnel sur données réelles** à cause du vocabulaire de `scope` (E1) ; avis juridiques et votes échappent au journal principal (E2/E4). La conformité d'audit affichée n'est pas démontrée par les tests. Aucun P0.
