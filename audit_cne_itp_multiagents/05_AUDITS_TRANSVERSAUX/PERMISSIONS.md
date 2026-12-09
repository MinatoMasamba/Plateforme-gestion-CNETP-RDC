# AUDIT TRANSVERSAL B — COHÉRENCE DES PERMISSIONS

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 0. Trois régimes de permission
| Régime | Source | Où il décide | Risque |
|---|---|---|---|
| Legacy `CTCMembership` | `governance/models.py:359-387` | `get_ctc_context` repli (`ctc_views.py:132-138,248-263`) | accès sans mandat v3 (TESTÉ `test_st_matrix_v3.py:110-122`) |
| Drapeau `is_ctc_staff` | `core/models.py:14` ; attribué à tous les membres CTC | `IsCTCCoordinator`, `IsLegist`, `_is_ctc_member`, norms, payments | « coordinateur » = membre CTC tant que STAccessPolicy inactif |
| Mandat ST v3 | `active_st_mandate` (`phoenix_runtime.py:50-69`) + `mandate_capabilities` (`st_matrix.py:72-93`) | `st_operations.actor_mandate`, actions ST | seules les couches `st_*` sont mandatées |

`get_ctc_context` calcule les booléens legacy puis les écrase par `mandate_capabilities` (`ctc_views.py:295-361`) ; les clés absentes (`can_arbitrate_delays`, `can_transmit_directoire`, `can_translate_iso`, `can_eco_env_matrix`, `can_methodologie_chronogramme`, `can_enquete_publique`, `can_cadrage_industriel`, `can_upload_maps`) restent purement legacy.

## 1. Matrice capacités ST v3 (extrait)
| # | Sous-rôle | Pôle | Head | Route | Approuve | Arbitre/Transmet (legacy) | Fast-entry | PTN | Grand livre | Légistique | Audit | Admin | Confirme |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-5 | coordonnateur | ST | non | ✓ | — | ✓ legacy | — | — | — | — | — | — | — |
| 6 | assistant_executif | ST | non | — | ✓ | — | — | — | — | — | — | — | — |
| 7 | chef_logistique | ST | non | **aucune** | — | — | — | — | — | — | — | — | — |
| 8 | chef_planification | ST-P1 | oui | — | — | — | — | — | — | — | SC | — | ✓ |
| 9 | suivi_indicateurs | ST-P1 | non | — | — | — | — | — | — | — | SC | — | — |
| 10 | chef_documentation | ST-P2 | oui | — | — | — | ✓ | ✓ | — | — | — | — | ✓ |
| 11 | operateur_saisie | ST-P2 | non | — | — | — | ✓ | — | — | — | — | — | — |
| 12 | gestionnaire_ptn | ST-P2 | non | — | — | — | — | ✓ | — | — | — | — | — |
| 13/14 | expert_juridique | ST-P3 | oui | — | — | — | — | — | ✓ | ✓ | ST | — | ✓ |
| 15/16 | gaf | ST-P3 | non | — | — | — | — | — | ✓ | — | — | — | — |
| 17 | chef_appui | ST-P4 | oui | — | — | — | — | — | — | — | — | ✓ | ✓ |
| 18 | it_sg_itp | ST-P4 | non | — | — | — | — | — | — | — | — | ✓ | — |
| 19 | communicateur | ST-P4 | non | — | — | — | — | — | — | — | — | — | — |

Sous-rôles legacy hors matrice (veille, sauvegardes_ci, économiste, planif_recons, scientifique, enquêtes, FEC, SIG) : capacités de contexte **VISIBLE** (masquage UI) surtout, garde serveur seulement pour les actions `CTCReviewActionView`/`CTCMethodologyActionView`/`CTCIndustrialActionView`.

## 2. Sur-octrois
- **P0-1** `public-amendments` : `get_permissions` renvoie `AllowAny` pour `create/list/retrieve` **et toute action non listée**, donc `pending_review` (`api/v1/public/views.py:25-30,111-121`) ; `get_queryset` non filtré (`:40-52`) ; sérialiseur expose email/notes. Anonymes → toutes les soumissions (PII). CODE/NON TESTÉ.
- **P1-2** `IsCTCCoordinator` ≡ `is_ctc_staff` sans STAccessPolicy (`api/v1/permissions.py:22-34`) → paiements, amendements, experts, réunions, norms ouverts à tout membre CTC. Dérive sémantique.
- **P1-3** `ctc_instruction_create` ne teste que `CTCMembership.exists()` (`ctc_views.py:1722-1723`) → tout membre CTC émet une instruction globale.
- **P1-4** Repli legacy sans mandat après bascule (`ctc_views.py:132-138`) ; TESTÉ et documenté (`test_st_matrix_v3.py:110-122`). Vecteur de contournement (À ARBITRER).
- **P2-5** `code_lookup` sans `actor()` (`api/v1/st_ged_views.py:370-381`) → référentiel codes interrogeable par tout authentifié.
- **P2-6** `LegisticReviewViewSet` lecture globale `IsAuthenticated` (`validation/views.py:65,129`).
- **P2-7** `IsLegist` ne vérifie pas le rôle légiste (`api/v1/permissions.py:181-191`).
- **P2-8** `ctc_copil_rapport` seulement `login_required` (`ctc_views.py:1765-1773`).
- **P3-9** QR traçabilité sans périmètre (`ctc_views.py:1674-1691`).
- **P3-10** contexte élargi (statistics, directory, traceability) calculé pour tous.

## 3. Opérations légitimes impossibles
- **Arbitrage retards** : `can_arbitrate_delays` calculé mais aucune route d'arbitrage. INDISPONIBLE.
- **Transmission Bureau Directoire** : `can_transmit_directoire` sans consommateur serveur. INDISPONIBLE.
- **Décision finale** : 409 volontaire (`ctc_views.py:1576-1580`). À ARBITRER/INDISPONIBLE.
- **Suppléance adjoint** : non modélisée (mandat unique, pas de champ remplaçant). INDISPONIBLE.
- **Espace légistique d'un juriste v3 pur** : `_is_ctc_member` teste `is_ctc_staff`/superuser (`validation/views.py:131-132`) → 403 après `reset_legacy_access`. BUG.
- **Annuaire/CV expert v3 pur** : exige `CTCMembership` (`web/ctc_expert_views.py:17-19`) → 403. BUG.
- **Demande/instruction v3 pur** : exige `CTCMembership` (`ctc_views.py:1048,1722`) → 403. BUG/incohérence.

## 4. Contournements de séparation des tâches
1. Absence de mandat obligatoire en legacy (toutes actions CTC).
2. `IsCTCCoordinator` trop large.
3. Auto-assignation puis auto-validation du toilettage (`validation/views.py:252-310`).
4. `set_step` saute des étapes jusqu'à HOMOLOGATED/PUBLISHED sans capacité Phoenix (`validation/views.py:312-338` vs `phoenix_workflow.py:152-153`).
5. `is_ctc_staff` déverrouille/supprime des commentaires d'autrui (`norms/views.py:395-401,457`).
6. Bonnes pratiques locales : `confirm_record` interdit l'auto-confirmation, `decide_opinion` exige l'autre co-chef.
7. Actions non couvertes par la matrice : instruction, code_lookup, QR.

Aucune comparaison par sous-chaîne de rôle trouvée dans les contrôles (égalités d'ensembles).

## 5. Verdict
**Cohérence partielle.** Noyau ST v3 correctement mandaté et borné ; périphérie legacy (API, `IsCTCCoordinator`, `is_ctc_staff`, vues web) plus large que la matrice. Trois régimes effectifs (legacy, drapeau staff, mandat), pas deux. Priorités : P0 public-amendements ; P1 IsCTCCoordinator, repli legacy, instruction, `set_step` ; opérations légitimes impossibles et trois régressions v3 pures. Refus légitimes à préserver : 403 hors vues autorisées, 403 hors `visible_processus`, 409 décision finale, anti-auto-confirmation, autre co-chef.
