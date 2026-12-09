# MATRICE RÔLES ↔ MODULES

Trois nomenclatures distinctes, à ne pas confondre :
1. **19 sous-rôles logiciels CTC** (circuit LEGACY, `web/ctc_views.py:45-90`).
2. **19 postes ST v3** (matrice `apps/governance/st_matrix.py`, codes `ST-V3-01..19`, 5 pôles).
3. **24 postes institutionnels Phoenix** (`docs/migration_organisation/REFERENTIEL_PHOENIX.md`, 5 pôles).

L'audit porte sur les 19 sous-rôles CTC. Les correspondances ST v3/Phoenix sont indicatives et ne valent pas habilitation automatique.

## Pôle 1 — Direction des Opérations (`_DIRECTION_SUBS`)

| # | Sous-rôle CTC | Poste ST v3 | Modules / fichiers principaux |
|---|---|---|---|
| 01 | `coordonnateur_principal` | ST-V3-01 | `web/ctc_views.py` (validation, transmission, instructions, retards), `templates/ctc/app/components/{space_home,dossiers_view,delays_view,hub...}.html`, `st_reports.py`, `st_operations.py` |
| 02 | `coordonnateur_adjoint` | ST-V3-02..05 | idem 01 ; `st_permissions.py`, `phoenix_runtime.py`, `ctc_experts.py` |
| 03 | `assistant_executif` | ST-V3-06 | `st_admin.py`, `st_admin_models.py`, `st_admin_views.py`, `templates/ctc/app/components/{reception_workspace,post6_admin,ctc_requests_module,executive_assistant_module}.html` |

## Pôle 2 — Analyse et Ingénierie Documentaire (`_ANALYSE_SUBS`)

| # | Sous-rôle CTC | Poste ST v3 | Modules / fichiers principaux |
|---|---|---|---|
| 04 | `veille_acgt` | expertise (veille) | `apps/validation/models.py` (ISOReview), `CTCReviewActionView` (`ctc_views.py`), `widget_traduction_iso.html` |
| 05 | `veille_sg` | expertise (veille) | idem 04 (rôle consultation) |
| 06 | `expert_juridique` | ST-V3-13/14 | `st_legal.py`, `st_legal_models.py`, `st_legal_views.py`, `legal_view.html`, `ctc_legal` |
| 07 | `sauvegardes_ci` | expertise | revues environnementales, `MULTI_REVIEW` |
| 08 | `planification_recons` | ST-P1 | chronogramme, jalons, `st_operations.py`, espaces P1 |
| 09 | `economiste_foner` | expertise | revues économiques/financières |
| 10 | `scientifique_inbtp` | expertise | revues scientifiques/méthodologiques |

## Pôle 3 — Logistique, Communication et Relations Extérieures (`_LOGISTIQUE_SUBS`)

| # | Sous-rôle CTC | Poste ST v3 | Modules / fichiers principaux |
|---|---|---|---|
| 11 | `gaf` | ST-V3-15/16 | `financial_module.html`, grand livre (`can_grand_livre`), `st_operations` |
| 12 | `responsable_enquetes` | ST (rattaché) | enquête publique, contributions/observations |
| 13 | `liaison_fec` | ST (rattaché) | consultation industrielle FEC, avis, réserves |
| 14 | `communicateur` | ST-V3-19 | annonces, publications, messagerie, `appstore` |

## Pôle 4 — Bureau d'Appui Technique et Numérique (`_NUMERIQUE_SUBS`)

| # | Sous-rôle CTC | Poste ST v3 | Modules / fichiers principaux |
|---|---|---|---|
| 15 | `sig_beau` | expertise | SIG, cartes, couches (`can_...`), étape GEOSPATIAL |
| 16 | `sig_ovd` | expertise | idem 15, périmètre OVD |
| 17 | `operateur_saisie` | ST-V3-11 | `st_ged.py`, `st_ged_models.py`, `st_files.py`, `st_ged_views.py`, `ged_workspace.html`, `indexation_view.html`, `ged-workspace.js` |
| 18 | `it_btc` | ST-P4 | `phoenix_admin.py`, `st_admin_dashboard.py`, paramètres, sauvegardes, journaux, `can_admin_system` |
| 19 | `it_sg_itp` | ST-V3-18 | idem 18 ; sécurité, restauration, continuité |

## Capacités ST v3 (`st_matrix.mandate_capabilities`)
`st_can_confirm`, `st_can_follow`, `st_can_manage_ptn`, `st_can_audit_st`, `st_can_audit_sc`, `can_fast_entry`, `can_grand_livre`, `can_legistique_ctc`, `can_admin_system`, `can_route_documents`, `can_approve_ctc_requests`.

## Écarts de rattachement déjà notés
- Le prompt place les agents 17-19 au « Pôle 4 », mais `st_matrix.py` range le poste 11 (GED) en `ST-P2` et `it_sg_itp` en `ST-P4`. À arbitrer.
- `chef_logistique` (ST-V3-07) existe dans la matrice mais n'est pas l'un des 19 sous-rôles CTC audités.
- `gestionnaire_ptn` (ST-V3-12), `suivi_indicateurs` (ST-V3-09), `chef_*` n'ont pas d'équivalent direct dans les 19 sous-rôles CTC.
