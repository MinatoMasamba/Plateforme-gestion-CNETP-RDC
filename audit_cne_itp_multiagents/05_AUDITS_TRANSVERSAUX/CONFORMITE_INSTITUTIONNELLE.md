# AUDIT TRANSVERSAL F — CONFORMITÉ INSTITUTIONNELLE

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ / NON TESTÉ / INDISPONIBLE / À ARBITRER.
Références : `doc/formation/Manuel_formation_CTC_cycle_normes_v1`, `Guide_formateur_CNE_ITP_v3`, `docs/NAVIGATION_CTC_WEB.md`, `docs/migration_organisation/REFERENTIEL_PHOENIX.md`, `docs/IMPLEMENTATION_ST_V3.md`, `RAPPORT ... RÉORGANISATION ... ADOPTÉE`.

## Constats
### F1 — P1 — Trois (voire quatre) référentiels de codes SC, dont un code fantôme `SC-ETR`
- Phoenix : `SC-IT, SC-SOCLE, SC-GF, SC-OH, SC-ESS, SC-BAT, SC-SE·GEO·RS` (`phoenix_reference.json` ; `phoenix_services.py:88`).
- Rapport adopté/catalogue : `SC-SOCLE, SC-IT, SC-GF, SC-OH, SC-VRD, SC-ENV, SC-BAT` (`rapport_adopte_2026_reference.json` ; `catalogue.py:7-12` ; `rapport_adopte_2026.py:31`).
- GED/tomes : **8 codes** incluant `SC-ETR` (`st_ged.py:16`).
- Prompt IA : `SC-ETR` pour équipements/réseaux (`ia_agent/services/prompts.py:30`), en contradiction avec `SC-VRD`.
Impact : `SC-ETR` non officiel, mapping de tome incomplet pour les codes Phoenix → risque de fusion/confusion entre SC. CODE/À ARBITRER.

### F2 — P1 — Les 19 postes ST v3 réutilisent les identifiants des 19 sous-rôles CTC historiques
`POSTS` réemploie `operateur_saisie` (ST-V3-11), `expert_juridique` (13/14), `gaf` (15/16), `it_sg_itp` (18), `communicateur` (19), `coordonnateur_principal/adjoint`, `assistant_executif` (`st_matrix.py:20-35`). `_effective_ctc_sub_role()` renvoie directement `mandate.poste.st_sub_role` (`ctc_views.py:132-138`) qui pilote les privilèges legacy et le shell.
Contradiction : `REFERENTIEL_PHOENIX.md:80,108` interdit explicitement l'attribution automatique entre rôles CTC et emplacements ST/Phoenix ; le manuel martèle la non-confusion. CODE/À ARBITRER (impact droits).

### F3 — P1 — Collision d'identifiants entre pôles distincts
`expert_juridique` = légiste du pôle Analyse (CTC legacy) **et** co-chef ST-P3 (13/14, seuls habilités aux avis) ; `gaf` = comptable Logistique legacy **et** chargé financier ST-P3 ; idem `communicateur`, `operateur_saisie`, `it_sg_itp`. Preuve : `ctc_views.py:61,68,71,79,81-83,89-92` ; `st_matrix.py:27-35` ; `st_legal.py:14`. CODE.

### F4 — P2 — 19 postes ST v3 vs 24 postes Phoenix : séparation réelle, correspondances implicites
Versions et résolveurs distincts (conforme), mais `ROLE_POLES` projette des rôles d'expertise historiques vers un pseudo-pôle `'expertise'` absent de `POLES` et des 5 pôles Phoenix (`st_matrix.py:5,9-15,37-40`). Les pôles ST v3 ne recouvrent pas les 5 pôles Phoenix. CODE/À ARBITRER.

### F5 — P2 — Sept SC : le compte est juste, les identités non
« 7 SC / 35 GT » verrouillé (`rapport_adopte_2026.py:31,117`), mais `st_ged.py:16` contient 8 clés et les libellés divergent (`SC-ENV` vs `SC-ESS`, `SC-VRD` vs `SC-SE·GEO·RS`). La contrainte « 7 SC » ne s'applique qu'au JSON adopté. CODE/À ARBITRER.

### F6 — P2 — Écarts doc/code reconnus mais non corrigés
`NAVIGATION_CTC_WEB.md:404-405` reconnaît 19/20/24 ; docstring « 6 postes Numérique » pour 5 réels (`ctc_views.py:13` vs `:92`). Le Guide v3 (A.3) admet qu'« aucun parcours applicatif de bout en bout n'a été exécuté ». DOC/CODE.

### F7 — P3 — Absence de test de non-confusion entre référentiels
`test_st_matrix_v3.py` vérifie les capacités des 19 postes ST mais aucun test croisé 24 Phoenix / 19 CTC ; `test_phoenix*` absents de la suite ciblée. NON TESTÉ.

## Points positifs
- Les nombres (7 SC, 19 sous-rôles CTC, 19 postes ST v3, 24 postes Phoenix, 22 COPIL) sont présents.
- Le code isole correctement les versions Phoenix/ST (`st-matrice-v3-2026-10-31` vs `phoenix-2026-10`).
- La distinction LEGACY/Phoenix des dossiers est portée par `circuit_version`.

## Verdict F
**Non conforme sur les identités.** La séparation par versions est correcte, mais la réutilisation littérale des sous-rôles CTC dans les 19 postes ST v3, la collision d'identifiants inter-pôles et le référentiel SC multiple avec `SC-ETR` fantôme contredisent le `REFERENTIEL_PHOENIX` adopté. À arbitrer avant toute attribution de droits. Aucun P0.
