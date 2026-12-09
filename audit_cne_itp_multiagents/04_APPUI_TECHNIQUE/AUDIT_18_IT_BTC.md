# AUDIT 18 — Administrateur technique BTC (`it_btc`)

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ (suites citées) / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 18, sous-rôle `it_btc` (rôle `IT_ADMIN`, structure BTC). Absent des 19 postes ST v3 ; rattaché par `ROLE_POLES['it_btc']='ST-P4'` (`st_matrix.py:40`). Poste 18 ST-V3-18 = `it_sg_itp` (`st_matrix.py:34`).
- Capacité `can_admin_system` (`ctc_views.py:349` ; `st_matrix.py:90`).
- Surfaces d'administration : Django admin (`phoenix_admin.py`, lecture seule sauf `NominationCTC`), console `/dashboard/administration/` (groupe `Administrateurs CNE-ITP`), Paramètres CTC (`#parametres`, `can_admin_system`), App Store admin.
- Modules : `phoenix_admin.py`, `phoenix_backup.py`, `web/ctc_settings_views.py`, `web/appstore_views.py`, `config/settings.py`, `parametres_module.html`, `console_admin_systeme.html` (orphelin), `deploy/update_prod.sh`.

## 2. Mission professionnelle
Exploitation technique : administration, paramètres, sauvegardes, fichiers, disponibilité des services, journaux techniques, gestion des incidents.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Admin Django Phoenix en lecture seule (sauf NominationCTC) | `phoenix_admin.py:15-27,48-94,110-113` | CODE |
| Console `/dashboard/administration/` : CRUD + journal d'audit | `apps/dashboard/console_urls.py` ; `console_permissions.py:28-44` ; `console_views.py:946-1005` | CODE |
| Paramètres CTC : notifications persistées/auditées | `ctc_settings_views.py:36-61` ; `test_ctc_settings.py` | CODE/TESTÉ |
| Sauvegarde : SQLite cohérente, archive médias + `.phoenix_documents`, manifeste, intégrité/FK/SHA256, permissions 0600/0700 | `phoenix_backup.py:40-86` ; `test_phoenix_backup.py:9-34` | CODE/TESTÉ |
| Drive sync réel, réservé `can_admin_system` | `ctc_settings_views.py:82-111` ; `test_ctc_settings.py:74-103` | CODE/TESTÉ |
| App Store admin : upload contrôlé, hash, quarantaine | `appstore_views.py:345-395` ; `test_appstore_admin_upload.py` | CODE/TESTÉ |
| Journal applicatif `logs/django.log` (INFO, sans rotation) | `settings.py:412-441` | CODE |
| Journal d'audit métier consultable (console admin) | `console_views.py:946-1005` | CODE/TESTÉ |
| Pièces Phoenix privées `.phoenix_documents` (0600/0700), sauvegardées | `phoenix_models.py:501-504` ; `phoenix_backup.py:53-79` | CODE |

## 4. Fonctionnalités manquantes / insuffisantes
- **Restauration opérationnelle** : aucun outil de reprise vers base active (`restore_phoenix` inexistant) ; `prepare_backup` ne fait qu'une restitution de contrôle interne. INDISPONIBLE/NON TESTÉ.
- **Rotation/rétention des sauvegardes** : aucune purge. INDISPONIBLE.
- **Planification** : aucune tâche Celery Beat de sauvegarde (`settings.py:337-350`). INDISPONIBLE.
- **PostgreSQL** : `prepare_backup` refuse ; seul SQLite couvert. INDISPONIBLE.
- **Monitoring/healthcheck/incidents** : aucun registre ; placeholders `#backups`/`#accounts` (`app.html:201-205`). INDISPONIBLE.
- **Écran « console admin système »** : `console_admin_systeme.html` = mockup orphelin (logs/KPI fictifs, boutons morts). INDISPONIBLE.

## 5. Problèmes d'interface
- Paramètres : notifications/sauvegarde/Drive réels ; autres réglages marqués indisponibles (honnête).
- `#backups` et `#accounts` = placeholders alors que le menu P4 les annonce (`st_spaces.py:117-124,237`).
- `console_admin_systeme.html` orphelin et fictif (ne pas le prendre pour une fonction).
- Console admin non liée au sous-rôle IT (groupe Django séparé).

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| B1 | P1 | Restauration non opérationnelle/ non testée / non documentée | `phoenix_backup.py:40-86` ; absence outil | Élevée |
| B2 | P2 | Sauvegarde manuelle, sans rotation ni planification | `settings.py:337-350` | Élevée |
| B3 | P2 | Divergence sauvegarde prod : `update_prod.sh` simple `cp`/`pg_dump` sans médias/vérif | `deploy/update_prod.sh:49-69` | Élevée |
| B4 | P2 | `django.log` sans rotation (croissance non bornée) | `settings.py:412-441` | Élevée |
| B5 | P2 | `console_admin_systeme.html` mockup orphelin (logs/KPI fictifs) | `console_admin_systeme.html:11-72` | Élevée |
| B6 | P2 | `can_admin_system` divergents : chef P4 inclus en Phoenix, exclu en legacy | `ctc_views.py:349,360-361` ; `st_matrix.py:90,37` (TESTÉ) | Élevée (À ARBITRER) |
| B7 | P2 | `it_btc` hors matrice, sans mandat Phoenix | `st_matrix.py:34,40` | Élevée (À ARBITRER) |
| B8 | P2 | Console admin non liée au sous-rôle IT (groupe manuel) | `console_permissions.py:9,28-33` | Élevée (À ARBITRER) |
| B9 | P3 | App Store admin réel mais permission = console, pas IT | `appstore_views.py:46-54` | Élevée |
| B10 | P3 | `st_admin_dashboard.py` mal nommé (poste 6, pas IT) | `st_admin_dashboard.py:1` | Élevée |

## 7. Permissions
- `can_admin_system` appliqué côté serveur sur sauvegarde et Drive (`ctc_settings_views.py:70,88`) ; tests 403 (`test_ctc_settings.py:54-59,74-82`).
- Deux définitions divergentes : legacy `sub_role in {it_btc,it_sg_itp}` vs Phoenix `role in (...) or (head and pole=='ST-P4')` (`ctc_views.py:349` ; `st_matrix.py:90`).
- Console admin via groupe Django, non rattachée au sous-rôle IT.
- `it_btc`/`it_sg_itp` ont des capacités identiques.

## 8. Expérience utilisateur
Paramètres réels pour notifications/sauvegarde/Drive, mais l'écran phare « administration système » est un mockup, les incidents/disponibilité n'ont aucun registre, et le poste IT ne reçoit pas automatiquement la console d'administration. Création de sauvegarde réelle ; restauration non qualifiée.

## 9. Recommandations
1. Ajouter `manage.py restore_phoenix` + test d'intégration ; documenter une procédure de reprise (RTO/RPO).
2. Unifier la sauvegarde prod (base + media + `.phoenix_documents` + manifeste + vérif) dans `update_prod.sh`.
3. Planification + rétention (Celery Beat + purge).
4. `RotatingFileHandler` pour `django.log`.
5. Aligner `can_admin_system` legacy/Phoenix ; trancher chef P4 et statut `it_btc`.
6. Rattacher la console admin au sous-rôle IT ou documenter.
7. Remplacer/retirer les placeholders `#backups`/`#accounts` et le mockup `console_admin_systeme.html`.
8. Brancher un monitoring réel (healthcheck DB, uptime, erreurs).

## 10. Verdict individuel
**Partiellement fonctionnel.** Création de sauvegarde et journal d'audit réels et protégés côté serveur ; mais la restauration n'est pas opérationnelle, incidents/disponibilité non outillés, l'écran d'administration système est un mockup orphelin, et la gouvernance des droits (`can_admin_system`, groupe console, place de `it_btc`) reste à arbitrer.
