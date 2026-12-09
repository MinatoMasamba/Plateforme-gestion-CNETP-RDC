# AUDIT 03 — Assistant exécutif (`assistant_executif`)

Audit en lecture seule. Niveaux CODE / TESTÉ (suite existante, non ré-exécutée) / VISIBLE / NON TESTÉ / À ARBITRER.

## 1. Identification
- Agent 03, poste ST-V3-06 « Assistant de direction et secrétaire de séance » (`apps/governance/st_matrix.py:22`), sous-rôle `assistant_executif`, espace `ST` (profil reception, `st_spaces.py:227`).
- Modules : `apps/governance/st_admin.py`, `st_admin_models.py`, `st_admin_dashboard.py`, `st_notifications.py`, `api/v1/st_admin_views.py`, `api/v1/mobile/ctc_views.py`, `web/ctc_views.py` (réception ~835-880, demandes ~1030-1161), templates `reception_workspace.html`, `post6_admin.html`, `ctc_requests_module.html`, `executive_assistant_module.html`, `templates/static/js/post6-admin.js`.
- Tests : `tests/test_post6_administration.py`, `tests/test_mobile_ctc_requests.py`.

## 2. Mission professionnelle
Enregistrer la réception administrative d'un dossier transmis par une sous-commission (contrôle du vote, des pièces, de l'expéditeur, accusé daté), traiter les demandes opérationnelles, notifier, tenir registre/historique et transmettre à l'opérateur de saisie.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| `STReception` transactionnel + pièces immuables | `st_admin_models.py:12-38` | CODE |
| Brouillon révisable + verrou de révision | `st_admin.py:63-118` | CODE |
| États BROUILLON/ANOMALIE/ENREGISTREE, anomalie motivée | `st_admin_models.py:15` ; `st_admin.py:108-110` | CODE |
| Pièces PDF/PNG/JPG ≤10 Mo, magic-bytes, SHA256 | `st_admin.py:122-152` | CODE |
| Enregistrement : SC confirmée, mandat expéditeur, projet+vote, vote >75 % | `st_admin.py:167-205` | CODE/TESTÉ |
| Idempotence + unicité AuditLog `registered` | `st_admin.py:170-171` ; `test_post6_administration.py:51-61` | TESTÉ |
| Accusé PDF figé (snapshot, SHA256, mentions) | `api/v1/st_admin_views.py:100-115` | CODE |
| Rapport de revue ajouté sans altérer l'accusé | `st_admin.py:127-132,155-162` | TESTÉ |
| Rectification tracée | `api/v1/st_admin_views.py:122-128` | CODE |
| Export CSV protégé contre injection de formules | `api/v1/st_admin_views.py:143-151` | CODE |
| File réception LEGACY + états pending/draft/anomaly/done | `ctc_views.py:835-880` ; `reception_workspace.html:23-77` | CODE/VISIBLE |
| Demandes : anti-doublon, notification assistants, décision motivée | `ctc_views.py:1030-1161` | CODE |
| Décision mobile verrouillée, 409, 423 | `api/v1/mobile/ctc_views.py:334-366` | CODE/TESTÉ |
| Notifications suivi postes 08/09 | `st_admin.py:54-60,206` | CODE |

## 4. Fonctionnalités manquantes
1. **Bordereau de transmission entrant** : aucun champ/référence ; seul l'accusé génère `REC-…` (`st_admin_models.py:12-28`, `st_admin.py:193-198`).
2. **Notification explicite vers poste 11** : suivi vers 08/09 seulement ; file GED alimentée par `received_at` (`st_admin.py:54-60,206`, `st_ged.py:35-40`).
3. **Transmission explicite à l'opérateur de saisie** : implicite via `mark_received` ; action manuelle refusée au poste 06 (`st_admin.py:199` ; `ctc_views.py:1435-1436`).
4. **Approbation n'ouvre aucun droit réel** : `permission_granted: False`, aucun consommateur du statut (`ctc_views.py:1137-1145` ; `api/v1/mobile/ctc_views.py:353-357`).
5. **Pas d'historique mobile** (demandes/réceptions/décisions) (`api/v1/mobile/ctc_views.py:318-332`).
6. **Checklist pièces attendues vs reçues** absente (`reception_workspace.html:58`, `st_admin.py:190-192`).
7. **Pas de suivi post-réception** pour le poste 06 (dossier sort de la vue) (`st_permissions.py:36-37`, `st_admin_dashboard.py:28`).

## 5. Problèmes d'interface
- Compteurs de chips incohérents : « à réceptionner » inclut brouillons/anomalies (`ctc_views.py:877-880` vs `reception_workspace.html:24-27,52,99`).
- « Ouvrir » un dossier enregistré échoue (absent du catalogue) (`post6-admin.js:61,79` ; `st_admin_views.py:138`).
- « Demandes à traiter » absente de la barre latérale (`ctc_views.py:383-388` ; `post6_admin.html:9`).
- Après ENREGISTREE, « Conserver le brouillon »/upload restent actifs → erreurs serveur (`post6-admin.js:27-28,43,45`).
- Branche legacy `executive_assistant_module.html:3-113` statique sans données.
- Registre sans tri/filtre ni acteur clair (`post6_admin.html:58-63`).

## 6. Bugs et incohérences
| # | Module | Comportement | Preuve | Gravité | Confiance |
|---|---|---|---|---|---|
| B1 | Demandes | Approbation sans effet réel malgré l'intitulé « ouverture de droits » | `ctc_views.py:1137-1145` ; `mobile/ctc_views.py:353-357` ; `models.py:472-514` | P1 (À ARBITRER) | Élevée |
| B2 | Mobile | Commentaire facultatif à `review_request` (web l'exige) | `mobile/ctc_views.py:346-357` vs `ctc_views.py:1134-1135` | P2 | Élevée |
| B3 | Audit | Doublon AuditLog à l'approbation web + `content_type` mal formé | `ctc_views.py:1142-1145` ; `ctc_audit.py:19-20,109-166` | P2 | Élevée |
| B4 | Notifications | Aucune notification vers poste 11 ; alertes vers 08/09 | `st_admin.py:54-60,206` ; `st_ged.py:35-40` | P2 | Élevée |
| B5 | Réception | Compteurs faux (double comptage brouillons/anomalies) | `ctc_views.py:877-880` | P3 | Élevée |
| B6 | Registre | Ouverture d'un dossier enregistré cassée | `post6-admin.js:61,79` ; `st_admin_views.py:138` | P3 | Moyenne-élevée |
| B7 | Demandes | Anti-doublon applicatif seulement, pas de contrainte d'unicité | `ctc_views.py:1057-1065` ; `models.py:504-507` | P3 | Moyenne |
| B8 | Notifications | Titulaire ST-V3-06 sans `CTCMembership` non notifié à la soumission | `ctc_views.py:1077-1087` vs `:284-290` | P3 | Moyenne-élevée |
| B9 | Gel | 423 (demandes) vs 403 (API réception) pour le même gel | `ctc_views.py:1038-1042,1108-1112` ; `st_operations.py:30-32` | P3 | Élevée |
| B10 | Réception | Ligne « done » sans `STReception` propose encore « Préparer » | `reception_workspace.html:62-66` ; `st_admin.py:80-81` | P3 | Moyenne |
| B11 | Tests | Test « groupe/SC croisé » incomplet | `test_post6_administration.py:113-116` vs `st_admin.py:90-91` | P3 | Élevée |

## 7. Permissions
- Écritures réception réservées au poste 06 (`st_admin.py:16-20`) via `secretary()` + mandat + `writable()` ; TESTÉ refus autre rôle (`test_post6_administration.py:103-110`).
- Lecture réceptions large (postes 1-6,8-11,13-14) y compris téléchargement des pièces (`st_admin.py:23-33` ; `st_admin_views.py:57-98`) — un peu large pour 8/9/13/14.
- Décision demande : web et mobile cohérents sur mandat ST-V3-06 ; legacy `EXECUTIVE` peut décider mais pas réceptionner (À ARBITRER).
- Rectification : poste 06 + gel + motif (`st_admin_views.py:122-128`).
- Approbation ≠ droit matérialisé (B1).

## 8. Expérience utilisateur
Points forts : vue unifiée « Registre & circuit », messages de limite explicites, formulaires guidés, feedback d'erreur. Points faibles : compteurs faux, état « à compléter » non nommé, navigation incomplète, registre peu exploitable, mobile limité, ambiguïté de l'approbation.

## 9. Recommandations
1. Trancher le sens de l'approbation (droit réel temporaire ou reformulation).
2. Unifier web/mobile (commentaire obligatoire, audit unique).
3. Corriger le doublon d'audit.
4. Notifier explicitement le poste 11 (et 10) à l'enregistrement.
5. Capturer le bordereau émetteur (référence + pièce) dans `STReception` et l'accusé.
6. Checklist pièces attendues/reçues avec blocage.
7. Corriger compteurs et état « à compléter ».
8. Réparer « Ouvrir » du registre et désactiver les actions en mode enregistré.
9. Compléter la navigation du poste 06.
10. Ajouter les tests manquants (notification 11, commentaire vide mobile, audit unique, compteurs, rejet SC croisé).
11. Réduire le périmètre de lecture des pièces ou le justifier.

## 10. Verdict individuel
**Fonctionnel avec réserves** (cœur réception solide et testé) mais **écarts P1/P2** : approbation sans effet réel (à arbitrer), contrat mobile divergent, audit dupliqué, absence de notification poste 11, bordereau absent. Confiance élevée (preuves CODE cohérentes ; JS/UI non exécutés).
