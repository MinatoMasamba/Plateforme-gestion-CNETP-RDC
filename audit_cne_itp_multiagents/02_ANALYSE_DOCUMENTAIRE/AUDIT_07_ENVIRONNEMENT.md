# AUDIT 07 — Expert environnemental (`sauvegardes_ci`)

Audit en lecture seule. Niveaux CODE / VISIBLE (captures historiques) / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 07, sous-rôle `sauvegardes_ci` (rôle legacy `ENVIRONMENTAL`, `web/ctc_views.py:62`), privilège `can_eco_env_matrix` (`ctc_views.py:325,745`).
- Pas de poste environnemental dans la matrice ST v3 (19 postes, `st_matrix.py:16-39`) ; `ROLE_POLES['sauvegardes_ci']='expertise'` (`st_matrix.py:39`).
- Modules : `apps/validation/models.py` (`EcologicalReview`), `web/ctc_views.py` (attribution ~149-223, `CTCReviewActionView` ~1246-1294), `templates/ctc/composants/matrice_impacts_eco_env.html`, `dashboard_module.html`, `app.html`, `apps/governance/models.py` (`check_all_reviews`), `apps/core/ctc_audit.py`.

## 2. Mission professionnelle
Prise en compte des impacts environnementaux : matrices, observations, justificatifs, réserves, conditions de clôture des examens.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Modèle `EcologicalReview` (`impact_matrix` JSON, `comments`, statuts) | `validation/models.py:66-88,7-14,73-77` | CODE |
| Migration cohérente | `validation/migrations/0002_...:25` | CODE |
| Admin : `impact_matrix` éditable | `validation/admin.py:24-30` | CODE |
| Audit (modèle suivi, `comments` tracé) | `ctc_audit.py:21,28,159-166` | CODE |
| Permissions serveur : rôle + affectation + étape + gel | `ctc_views.py:1246-1281` | CODE |
| Attribution automatique + notification HIGH | `ctc_views.py:168-190` | CODE |
| Clôture conditionnée (`status == APPROVED`) | `governance/models.py:874-892,883` | CODE |
| Widget rendu historique (capture) | `captures_ctc/par_role/07_sauvegardes_ci/...png` | VISIBLE (obsolète) |

## 4. Fonctionnalités manquantes
| Besoin | Constat | Niveau |
|---|---|---|
| Écran de décision monté | Widget `matrice_impacts_eco_env.html` orphelin depuis `e610a29d` ; shell inclut seulement `dashboard_module.html` (`app.html:217-218`) | INDISPONIBLE |
| Matrice d'impacts saisissable | `impact_matrix` jamais lu/écrit hors admin/migration | INDISPONIBLE |
| Justificatifs/pièces jointes | Aucun `FileField` sur `EcologicalReview` | INDISPONIBLE |
| Statut « réserve/conditionnel » | Statuts binaires APPROVED/REJECTED | À ARBITRER |
| Motif de refus obligatoire | `REJECTED` accepté avec feedback vide (`ctc_views.py:1279-1286`) | CODE |
| Réouverture après refus | `get_or_create` ne réinitialise pas ; revue sort de la file (`ctc_views.py:465-470,167-191`) | CODE |

## 5. Problèmes d'interface
- Régression : section « Outils de votre poste » et include du widget supprimés de `dashboard_module.html` par `e610a29d` (présents auparavant via `e24c59b3`, `1e6c5ce5`).
- Assignations → « Ouvrir le dossier » (lecture seule) faute de `detail_url` de traitement (`assignations_view.html:80-85`).
- `impact_matrix` présent mais jamais affiché/saisi ; même l'ancien widget n'avait pas de champs `name` persistés.
- Documentation obsolète (`docs/NAVIGATION_CTC_WEB.md:235,338,361-364,418-420`).

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| B1 | P1 | Widget de décision non monté (régression) → décision impossible via UI | `app.html:217-218` ; `dashboard_module.html` (aucun include) ; git `e610a29d` | Élevée |
| B2 | P1 | `impact_matrix` jamais alimentée (stub) | `validation/models.py:73-77` ; recherche globale | Élevée |
| B3 | P2 | Aucun justificatif rattachable à l'examen | `validation/models.py:66-88` | Élevée |
| B4 | P2 | Refus sans motif + impossible à rouvrir → dossier bloqué en MULTI_REVIEW | `ctc_views.py:465-470,1279-1286` ; `governance/models.py:883` | Élevée |
| B5 | P2 | Aucun membre ENVIRONMENTAL → revue créée PENDING non affectée → blocage définitif | `ctc_views.py:168-177` ; `governance/models.py:883` | Élevée |
| B6 | P3 | Attribution au 1er membre par id, sans équilibrage | `ctc_views.py:162,167-180` | Élevée |
| B7 | P3 | `CTCReviewActionView` sans `select_for_update` ni idempotence (re-décision possible tant que MULTI_REVIEW) | `ctc_views.py:1279-1287` | Élevée |

Absence normale/by design : pas de poste environnement en ST v3 (rôle legacy via `CTCMembership`).

## 7. Permissions
Barrière serveur solide : login, gel 423, type 404, expert 403, appartenance CTC/mandat 403, **sous-rôle obligatoire 403**, affectation nominative 404, étape MULTI_REVIEW 400, décision bornée 400 (`ctc_views.py:1246-1281`). Journalisation activée. Point à arbitrer : un expert affecté via `CTCMembership` mais porteur d'un mandat v3 d'un autre sous-rôle serait refusé (`:1271`).

## 8. Expérience utilisateur
Socle backend correct, mais l'expert ne dispose plus d'écran de décision ; la matrice et les justificatifs ne sont pas exploitables ; un refus bloque le dossier sans reprise. La capture historique confirme que l'écran existait (VISIBLE obsolète).

## 9. Recommandations
1. Réintroduire le montage conditionnel du widget (`can_eco_env_matrix`) ou une vue d'examen dédiée.
2. Brancher `impact_matrix` (formulaire + sauvegarde serveur) ou retirer la fausse promesse.
3. Ajouter pièces justificatives et motif de refus obligatoire, et une réouverture de revue `REJECTED`.
4. Décider du comportement si aucun membre `ENVIRONMENTAL` (blocage explicite/escalade).
5. Ajouter des tests (attribution, 403, refus/acceptation, clôture, réouverture).

## 10. Verdict individuel
**Partiellement fonctionnel (régression UI).** Le socle (modèle, attribution, permissions, condition de clôture) existe et est verrouillé, mais l'écran de décision n'est plus monté, la matrice et les justificatifs ne sont pas exploitables, et un refus bloque le dossier. Aucun test dédié.
