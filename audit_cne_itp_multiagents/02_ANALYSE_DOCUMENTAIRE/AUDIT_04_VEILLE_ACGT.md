# AUDIT 04 — Expert de veille ACGT (`veille_acgt`)

Audit en lecture seule. Niveaux CODE / VISIBLE / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 04, sous-rôle `veille_acgt` (`web/ctc_views.py:56-60`), rôle `ISO_EXPERT`, structure ACGT. Poste ST v3 : aucun (rôle rattaché au pôle `expertise`, `st_matrix.py:39`).
- Modules : `apps/validation/models.py` (`ISOReview`), `CTCReviewActionView` (`ctc_views.py:1246-1294`), `_initialize_ctc_reviews` (`ctc_views.py:149-223`), `templates/ctc/composants/widget_traduction_iso.html`, `templates/ctc/app/components/{dashboard_module,assignations_view}.html`, `templates/ctc/app/norme_read.html`, `apps/core/ctc_audit.py`, `apps/governance/models.py` (`check_all_reviews:874-892`).

## 2. Mission professionnelle
Vérifier l'harmonisation d'une norme avec l'ISO/SADC : consulter les références, comparer les clauses, rédiger des notes d'harmonisation, accepter/refuser de façon tracée.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Modèle `ISOReview` (status, harmonization_notes, iso_references) | `apps/validation/models.py:45-62` | CODE |
| Attribution automatique à la création du circuit | `ctc_views.py:149-223` | CODE |
| Liste examens en attente pour l'expert | `ctc_views.py:450-470` | CODE |
| Contrôles serveur décision : 423/404/403/400, sous-rôle, affectataire, étape | `ctc_views.py:1246-1294` | CODE |
| Écriture notes/dates | `ctc_views.py:1282-1286` | CODE |
| Audit des modifications `ISOReview` | `apps/core/ctc_audit.py:19-29,136-141,159-166` | CODE |
| Passage INDUSTRIAL quand tous APPROVED | `apps/governance/models.py:874-892` | CODE |

## 4. Fonctionnalités manquantes
1. **Widget de décision non monté** : `widget_traduction_iso.html` n'est inclus par aucun template ; seul `dashboard_module.html` est inclus et ne contient plus de bloc ISO (`app.html:216-220` ; `dashboard_module.html:268`). Régression depuis `e610a29d`.
2. **Références ISO non saisissables/affichées** : `iso_references` seulement dans l'admin Django (`validation/admin.py:18`) ; absent du widget et de `norme_read.html`.
3. **Comparaison de clauses absente** : aucun modèle/écran ; `ChangementVersion` existe mais n'est pas relié à `ISOReview`.
4. **Notes d'harmonisation confondues avec la décision** : un seul champ `feedback` → `harmonization_notes`, écrasé (`ctc_views.py:1282-1283`).
5. **Aucune pièce justificative rattachée à `ISOReview`** (`models.py:45-63`).
6. **« Traduction » dans l'intitulé** sans outil de traduction.
7. **Pas de lien de lecture de la norme depuis le widget** (uniquement via assignations).

## 5. Problèmes d'interface
- Widget décisionnel non visible dans le shell actif.
- Liste n'affiche que les examens non décidés ; aucun historique.
- Textarea 2 lignes pour des notes d'harmonisation ; pas de champ références.
- Documentation `NAVIGATION_CTC_WEB.md:231-238` périmée (annonce un parcours d'examen qui n'est plus monté).

## 6. Bugs et incohérences
| # | Module | Comportement | Preuve | Gravité | Confiance |
|---|---|---|---|---|---|
| 04-01 | UI revue | Formulaire ISO non monté (régression) | `app.html:216-220` ; `dashboard_module.html:268` ; `git e610a29d` | P1 | Élevée (CODE/INDISPONIBLE) |
| 04-02 | Attribution | 1er `ISO_EXPERT` par id, sans structure ACGT ni poste | `ctc_views.py:153-181` | P1 | Moyenne (CODE) |
| 04-03 | Rôles | `veille_sg` voit l'examen mais décision 403 | `ctc_views.py:451-453,1250-1253,1271` | P1 | Élevée (CODE) |
| 04-04 | Données | `iso_references` jamais alimenté par le circuit | `models.py:53` ; aucun usage hors admin | P3 | Élevée |
| 04-06 | Notes | Notes écrasées, décision et note confondues | `ctc_views.py:1282-1283` | P2 | Élevée |
| 04-08 | Refus | Refus accepté sans motif | `ctc_views.py:1279-1283` | P2 | Élevée |
| 04-09 | Processus | Refus sans notification ni reprise ; dossier bloqué en MULTI_REVIEW | `ctc_views.py:465-467,1279-1287` ; `models.py:874-892` | P2 | Élevée |
| 04-11 | Durcissement | Pas d'idempotence, pas de `atomic`, pas de 409 | `ctc_views.py:1282-1287` | P3 | Élevée |
| 04-12 | Tests | Aucun test dédié `ISOReview`/`CTCReviewActionView` | grep tests | P2 | NON TESTÉ |

Les refus 403/400/423 sont légitimes (pas des bugs).

## 7. Permissions
- Décision strictement `veille_acgt`, examen attribué à l'expert, étape MULTI_REVIEW : `ctc_views.py:1262-1281`.
- Sous-rôle dérivé de l'acronyme de structure (asymétrie ACGT/None).
- Aucun canal alternatif d'écriture d'`ISOReview` (mobile/API) trouvé.

## 8. Expérience utilisateur
Parcours court (lire → noter → accepter/refuser) mais appauvri : pas de références, clauses ni preuves ; décision inatteignable dans l'UI actuelle ; pas d'historique ; pas de reprise après refus.

## 9. Recommandations
1. Remonter un formulaire de revue dans le shell actif (assignations/dossiers).
2. Filtrer l'attribution sur ACGT ou prévoir une réattribution.
3. Trancher le rôle de `veille_sg` (consultation seule) et l'aligner.
4. Exposer `iso_references` dans le widget et la fiche de lecture.
5. Décider du besoin de comparaison de clauses (note libre vs table de correspondance).
6. Exiger un motif pour un refus ; notifier ; prévoir une réouverture.
7. Ajouter pièce justificative/preuve liée à l'examen (à arbitrer).
8. Durcir (idempotence, transaction, 409) et ajouter des tests.

## 10. Verdict individuel
**Partiellement fonctionnel.** Le socle (`ISOReview`, audit, étape MULTI_REVIEW) et la protection serveur existent, mais la chaîne fonctionnelle ACGT est interrompue : widget non monté, attribution non conforme au poste, références/comparaison/preuves absentes, refus sans motif ni reprise. Aucun test exécuté (CODE/NON TESTÉ).
