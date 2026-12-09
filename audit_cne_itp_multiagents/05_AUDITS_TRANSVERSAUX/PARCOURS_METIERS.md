# AUDIT TRANSVERSAL A — COHÉRENCE DES PARCOURS MÉTIERS

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ / NON TESTÉ / INDISPONIBLE / À ARBITRER.
Deux circuits coexistent : **LEGACY** (`CTCProcessus` + `apps/validation`, shell `/ctc/`) et **ST v3/GED** (réception poste 6 + GED postes 10/11, réutilisant `CTCProcessus` en `circuit_version='LEGACY'`).

## 1. Cartographie du parcours
| # | Transition | Acteur | Reçoit | Prérequis | Interface | Opération | Résultat | Suivant | Preuve |
|---|---|---|---|---|---|---|---|---|---|
| T0a | SC/Experts → CTC (LEGACY) | `assistant_executif` | processus RECEPTION | `received_at` nul | montée `#dossiers` (`dossiers_view.html:161-170`) ; endpoint `ctc_views.py:1459` | `receive` | `received_by/at` | `_STAGE_FOR_ROLE` + notif | CODE/VISIBLE |
| T0b | SC → CTC (ST v3 poste 6) | ST-V3-06 | `STReception` + pièces | vote>75 %, PROJECT+VOTE, mandat expéditeur | montée `reception_workspace`/`post6_admin` → API | save/register | ENREGISTREE, snapshot, SHA256 | file poste 11 (`ctc_views.py:837`) | TESTÉ |
| T1a | Réception → indexation LEGACY | `operateur_saisie` | dossier | `received_at`, `can_fast_entry` | montée hors v3 (`dossiers_view.html:171`) | `index` | `indexed_at` **seul** | stage | CODE |
| T1b | Réception → indexation ST v3 | ST-V3-11 (code ST-V3-10) | dossier+pièces+rapport+code | rapport réel, code, `verified`, SHA256 | montée `#indexation`/`#ged` → API | upload/index | `NormeVersion`, `STGEDIndexation`, `indexed_at` | file GED | TESTÉ |
| T2a | → validation intro (Dossiers) | coordonnateur | dossier indexé | `indexed_at` (+ rapport/confirmation en v3) | montée `dossiers_view.html:187` | `validate_intake` | `mark_intake_validated` **+ `_initialize_ctc_reviews`** | — | CODE/VISIBLE |
| T2b | → validation intro (Coordination) | coordonnateur | dossier | idem | montée `space_home` | `validate` | `mark_intake_validated` **SANS `_initialize_ctc_reviews`** | — | CODE (divergence) |
| T3 | Étape 2 SIG | sig_beau/ovd/it | dossier GEOSPATIAL | `requires_sig` (admin only) | **aucune** (orpheline) | — | `mark_sig_completed` jamais appelé | impossible | INDISPONIBLE |
| T4a | Examens parallèles | veille/juriste/CI/FONER/planif/INBTP | `*Review` | MULTI_REVIEW, affectation | **orpheline** (widgets) ; ancres mortes | `CTCReviewActionView`/`CTCMethodologyActionView`/API légistique | statuts, `check_all_reviews` | `my_pending_reviews` | CODE / INDISPONIBLE |
| T4b | Examens ST v3 | ST-V3-10/13/14 | dossier | idem | montée `legal_view` (avis STLegal ≠ LegisticReview) | avis v3 | `STLegalOpinion` (n'alimente pas `check_all_reviews`) | `visible_processus` | TESTÉ non raccordé |
| T5 | → consultation FEC | `liaison_fec` | `IndustrialConsultation` | INDUSTRIAL | **orpheline** | accept/refuse | statut + `industrial_completed_at` | stage | CODE/INDISPONIBLE |
| T6 | FEC → transmission Pilotage | coordonnateur | dossier INDUSTRIAL | revues+FEC+non signé | **aucune** (hub orphelin) | `ctc_transmit_pilotage` | `mark_signed_out` | President/Rapporteur + notif | CODE/INDISPONIBLE |
| T7 | CTC → Pilotage | Président & Rapporteur | dossier SIGNED_OUT | stage SIGNED_OUT | monté `/pilotage/.../receptionner/` | accusé | timestamps, gate `ctc_handoff_complete` | pending_reception | TESTÉ partiel |

## 2. Ruptures
### P0 — bloquant
- **P0-1** Transmission Pilotage : `mark_signed_out` appelle `norme.transition_to('PILOTAGE_REVIEW')` (`governance/models.py:894-903`) alors que `workflow_transitions()` ne l'autorise que depuis LEGISTIC_REVIEW/PUBLIC_INQUIRY (`norms/models.py:190-205`) ; un dossier CTC est en INTERNAL_REVIEW/CTM_REVIEW → `ValueError` (`models.py:212-215`). Vue non atomique (`ctc_views.py:1343`) → état à moitié écrit, retry « déjà transmis », notifications jamais parties. CODE/NON TESTÉ, confiance élevée.
- **P0-2** Étapes 3 (examens) et 4 (FEC) sans interface montée : widgets orphelins (`widget_traduction_iso`, `matrice_impacts_eco_env`, `methodologie_chronogramme`, `livre_cadrage_industriel`, `console_legistique_ctc`) ; ancres `widget-*` inexistantes ; `dossiers_view` n'a pas d'action MULTI_REVIEW/INDUSTRIAL. CODE/VISIBLE/NON TESTÉ.
- **P0-3** Transmission sans bouton accessible (hub orphelin). CODE/INDISPONIBLE.

### P1 — fort
- **P1-1** SIG cul-de-sac (`mark_sig_completed` sans appelant). 
- **P1-2** En ST v3, revues non attribuables (CTCMembership vide en prod, aucun poste analytique en matrice). 
- **P1-3** Circuit juridique v3 ne débloque pas `check_all_reviews` (LegisticReview vs STLegal*). 
- **P1-4** Deux chemins de validation d'introduction divergents (T2a crée les examens, T2b non).
- **P1-5** Retour SC terminal (aucune reprise).

### P2 / P3
- **P2-1** `veille_sg` ne peut valider l'examen ISO (403). **P2-2** rejets sans notification. **P2-3** méthodologie sans garde d'étape. **P2-4** indexation LEGACY sans document. **P2-5** duplication interfaces Pilotage.
- **P3** Rapporteur force le statut sans validation ; 404 au lieu de 400 ; doc obsolète.

## 3. Les cinq cas
- **Normal** : ST v3 instrumenté et testé jusqu'à l'introduction (T0b→T2b). En LEGACY, échec après T2 (étapes 3-6 inaccessibles).
- **Incomplet** : gardes présents (GED, validation) ; LEGACY pur peut valider sans rapport SC (À ARBITRER).
- **Interdit** : sous-rôles vérifiés, gel 423, affectation nominative — sauf P1-2/P2-1.
- **Erreur** : décisions invalides → 400 ; transmission non atomique (P0-1).
- **Retour** : GED géré et testé ; LEGACY terminal (P1-5).

## 4. Verdict
**Incohérence structurante.** Le parcours n'est complet et prouvé que jusqu'à la validation d'introduction ST v3/GED. Au-delà : ruptures de transmission (P0-1), interfaces orphelines (P0-2/P0-3), doublons de chemins (réception, indexation, validation, juridique, Pilotage) et incompatibilité LEGACY/ST v3 (P1-2/P1-3). Absences normales : moteur SIG 3D, montants financiers, indexation LEGACY sans document (à arbitrer). Aucun test d'intégration T0→T7.
