# AUDIT 02 — Coordonnateur adjoint (`coordonnateur_adjoint`)

Audit en lecture seule. Niveaux CODE / TESTÉ (délégation Phoenix, isolement) / VISIBLE / NON TESTÉ.

## 1. Identification
- Agent 02, sous-rôle `coordonnateur_adjoint`, postes ST-V3-02 à ST-V3-05 (`apps/governance/st_matrix.py:18-21`).
- Principal : ST-V3-01. Référentiel `st-matrice-v3-2026-10-31` (19 postes, 5 organes, 4 pôles).
- Modules : `web/ctc_views.py`, `web/ctc_experts.py`, `st_matrix.py`, `st_spaces.py`, `st_permissions.py`, `phoenix_runtime.py`, `phoenix_services.py`, `phoenix_models.py`, `api/v1/permissions.py`, `space_home.html`, `delays_view.html`.

## 2. Mission professionnelle
Vérifier habilitations réelles, suppléance, opérations communes avec le principal, restrictions, validations autorisées, suivi des retards, traçabilité des actions.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Sous-rôle par mandat actif prioritaire, repli CTC | `ctc_views.py:132-138` | CODE |
| Mandat actif = statut ACTIVE + dates + version | `phoenix_runtime.py:50-69` | CODE |
| Capacités adjoint identiques au principal | `st_matrix.py:91` ; `ctc_views.py:310-312` | CODE |
| Validation introduction ouverte aux deux | `ctc_views.py:1480-1481,1556-1557` ; `space_home.html:74-81` ; `dossiers_view.html:187-194` | CODE/VISIBLE |
| Liste retards calculée (≥14 j) | `ctc_views.py:807-810` | CODE |
| Délégation documentaire Phoenix | `phoenix_models.py:394-416` ; `phoenix_services.py:130-138` ; `tests/test_phoenix_operations.py:292-305` | CODE/TESTÉ |
| Journal ST avec mandat | `phoenix_models.py:579` ; `st_operations.py:228-230` | CODE |
| Portées d'audit déclarées | `st_spaces.py:134-140,257-270` | CODE |
| Journal par visibilité de mandat | `st_permissions.py:60-76` ; `ctc_experts.py:164-207` | CODE/TESTÉ |

## 4. Fonctionnalités manquantes
1. **Suppléance de coordination absente** : `MandatOrganisation.capacity` n'a que ORGANISATION/HOMOLOGATION/PUBLICATION (`phoenix_models.py:343`) ; `mandate_capabilities` ne lit pas `delegated_from` (`st_matrix.py:72-93`).
2. **Aucune distinction principal/adjoint** : mêmes booléens, mêmes endpoints (`st_matrix.py:91`, `ctc_views.py:310-312,1480,1556`).
3. **Décision finale impossible** : 409 `ctc_views.py:1576-1580` ; `validated_at` jamais posé (`:1585`).
4. **Arbitrage des retards sans acte** : « Décider » → `#dossiers` (`delays_view.html:23`) ; `can_arbitrate_delays` jamais vérifié côté serveur.
5. **Délégation non propagée au CTC/ST** : `has_organisation_action` n'est appelé que dans Phoenix (`phoenix_workflow.py:35,53,172,245` ; `web/phoenix_views.py:424-428`).
6. **Portées d'audit non alimentées** (voir §6).

## 5. Problèmes d'interface
- Retards sans action réelle (`delays_view.html:21-24`).
- « Valider l'entrée » limité à la réception ; texte d'attente figé (`space_home.html:75-79`).
- Test de sous-chaîne en gabarit (`dossiers_view.html:187`).
- Aucun signal de suppléance/délégation à l'écran.

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| B1 | P1 | Décision finale structurellement bloquée (409) | `ctc_views.py:1576-1580` | Élevée |
| B2 | P1 | Suppléance/délégation de coordination inexistante (Phoenix seulement) | `st_matrix.py:72-93` ; `phoenix_services.py:134-138` | Élevée |
| B3 | P1 | `audit_scope_for` déclare `{st,st_pole,system}` mais aucune écriture n'utilise ces scopes → audit croisé vide | `st_spaces.py:134-140` ; `ctc_views.py:1591-1593` ; `st_admin.py:38-42` ; `st_ged.py:81` ; `st_legal.py:45,55` | Élevée |
| B4 | P2 | Actes CTC ne journalisent ni mandat ni poste | `apps/core/models.py:54-74` ; `ctc_views.py:1591-1593` ; `st_operations.py:228-230` | Élevée |
| B5 | P2 | `visible_st_journal` ignore les actes des membres `st_pole` | `st_permissions.py:72-73` vs `st_spaces.py:137` | Élevée |
| B6 | P2 | Droits de coordination acquis sans mandat actif (legacy) | `ctc_views.py:132-138,254-269,1480,1556` | Élevée |
| B7 | P3 | `active_st_mandate` ne contrôle pas `poste.status` ni `appointment_reference` | `phoenix_runtime.py:50-69` vs `st_operations.py:20-31` | Moyenne |
| B8 | P3 | Test sous-chaîne gabarit | `dossiers_view.html:187` | Élevée |
| B9 | P3 | Doc mélange 19/20/24 postes | `docs/NAVIGATION_CTC_WEB.md:122,405` | Élevée |

Aucun P0 : validation/consolidation vérifient sous-rôle et gel (`ctc_views.py:1552-1557,1519-1524`).

## 7. Permissions
| Capacité | Principal | Adjoint | Contrôle serveur | Preuve |
|---|---|---|---|---|
| `st_matrix_v3` | oui si mandat | oui si mandat | dérivé mandat | `st_matrix.py:81` |
| `can_route_documents` | oui | oui | non revérifié dans action | `st_matrix.py:91` |
| `can_arbitrate_delays` | oui | oui | aucun | `ctc_views.py:310` |
| `can_transmit_directoire` | oui | oui | non observé | `ctc_views.py:312` |
| `validate_intake` | oui | oui | sub_role (repli legacy) | `ctc_views.py:1480` |
| Décision finale | bloquée | bloquée | 409 codé en dur | `ctc_views.py:1578-1580` |
| Délégation `delegated_from` | Phoenix only | Phoenix only | `has_organisation_action` | `phoenix_services.py:134-138` |

Lecture : tous les processus (`st_permissions.py:34-35`). Refus 403 hors coordonnateurs = légitime.

## 8. Expérience utilisateur
Mêmes outils que le principal mais aucune suppléance ni délégation affichée ; arbitrage réduit à une navigation ; décision finale annoncée indisponible. Impression de parité alors que la chaîne ne peut être conclue.

## 9. Recommandations
1. Implémenter une suppléance explicite (capacité ou `suppleant_de`) lue par `mandate_capabilities` + endpoints.
2. Trancher la hiérarchie principal/adjoint.
3. Raccorder le circuit de commentaire du pôle 1 ou retirer l'illusion du bouton.
4. Créer un acte d'arbitrage réel et appliquer `can_arbitrate_delays` côté serveur.
5. Aligner les `scope` d'écriture ou adapter `audit_scope_for`/`build_traceability`.
6. Journaliser mandat/poste dans les actes CTC.
7. Étendre `visible_st_journal` aux actes `st_pole`.
8. Durcir `active_st_mandate` (poste.status, appointment_reference).
9. Corriger le test `in` du gabarit.
10. Clarifier la doc 19/24 postes.

## 10. Verdict individuel
**Partiellement fonctionnel (rôle peu différencié).** Infrastructure de mandat et délégation documentaire Phoenix solides et testées, mais non exploitées par le rôle adjoint : suppléance absente, arbitrage non opérant, décision finale bloquée, audit croisé non alimenté. Aucun test dédié à l'adjoint.
