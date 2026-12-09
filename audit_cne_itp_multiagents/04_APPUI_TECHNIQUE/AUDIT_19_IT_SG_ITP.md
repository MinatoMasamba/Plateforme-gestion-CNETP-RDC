# AUDIT 19 — Administrateur technique SG-ITP (`it_sg_itp`)

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ (suites citées) / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 19, poste ST-V3-18 « Chargé de l'appui techniques (informatique) » (`st_matrix.py:34`), sous-rôle `it_sg_itp`, pôle ST-P4.
- Capacité `can_admin_system` (`st_matrix.py:90` ; `ctc_views.py:349`) ; portée d'audit `admin_systeme={st,st_pole,system}` (`st_spaces.py:139,266-267`).
- Menu v3 poste 18 : espace P4, comptes, sauvegardes/incidents, travaux (`st_spaces.py:178-181`). Vues autorisées incluent `parametres`,`dossiers`,`accounts`,`backups` ; **pas `drive`** (`st_spaces.py:200-216`).
- Console admin réelle : groupe `Administrateurs CNE-ITP`/superuser (`console_permissions.py:28-44`). Admin Django Phoenix lecture seule sauf `NominationCTC`.
- Modules : `phoenix_backup.py`, `phoenix_admin.py`, `st_matrix.py`, `st_spaces.py`, `ctc_settings_views.py`, `config/settings.py`, `parametres_module.html`, `deploy/update_prod.sh`, `.env.production`, `docker-compose.yml`.

## 2. Mission professionnelle
Habilitations réelles, sécurité, procédures d'exploitation, restaurations documentées, continuité du service.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Poste ST-V3-18 + `can_admin_system` | `st_matrix.py:34,90` | CODE |
| Portée d'audit `admin_systeme` | `st_spaces.py:139,266-267` | CODE |
| Sauvegarde SQLite réelle (copie cohérente, archive, manifeste, intégrité/FK/SHA256, 0600/0700) | `phoenix_backup.py:40-86` | CODE |
| Test de sauvegarde/restauration de contrôle | `tests/test_phoenix_backup.py:9-34` | TESTÉ |
| Paramètres : sauvegarde + Drive réservés `can_admin_system`, contrôle serveur | `ctc_settings_views.py:65-111` | CODE |
| Config sécurité production (`.env.production` : SSL, cookies, HSTS) | `.env.production:2-16` | VISIBLE |
| DEBUG défaut False | `settings.py:10` | CODE |
| JWT (HS256, 15 min/7 j, rotation, blacklist) | `settings.py:219-231` | CODE |
| Sessions base, SameSite=Lax | `settings.py:305,274` | CODE |
| Console admin réelle (comptes, rôles, journal) | `console_permissions.py:28-44` ; `console_views.py:946-1005` | CODE |

## 4. Fonctionnalités manquantes / insuffisantes
- **Restauration d'exploitation** : `prepare_backup` fait une restitution de contrôle interne (même hôte/disque/processus) ; aucun runbook, RTO/RPO, ni test de reprise sur environnement neuf. INDISPONIBLE/NON TESTÉ.
- **Sauvegarde planifiée / rétention / hors site / chiffrement** : absentes. INDISPONIBLE.
- **PostgreSQL** : non couvert par `prepare_backup` (503). INDISPONIBLE.
- **Registre d'incidents / supervision / healthcheck** : absents (`#backups`/`#accounts` placeholders `app.html:201-205`). INDISPONIBLE.
- **Gestion des comptes par le rôle** : console réservée à un groupe manuel, non rattachée au poste 18. INDISPONIBLE (placeholder déclaré).

## 5. Problèmes d'interface
- Placeholders « Comptes et accès » et « Sauvegardes et incidents » alors que la mission du poste les annonce (`st_spaces.py:237`).
- Pas d'écran de runbook/incident/uptime.
- Documentation (`IMPLEMENTATION_PHOENIX.md:77`) évoque une « restauration contrôlée » sans étapes exécutables.

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| C1 | P1 | `it_sg_itp` et `it_btc` ont des droits identiques ; séparation réelle absente | `st_matrix.py:90` ; `ctc_views.py:349` | Élevée (À ARBITRER) |
| C2 | P1 | Gestion des comptes non rattachée au rôle ; console = groupe manuel | `console_permissions.py:28-44` ; `app.html:201-202` | Élevée |
| C3 | P1 | Preuve de restauration limitée (même hôte/disque/processus) | `phoenix_backup.py:66-79` | Élevée |
| C4 | P0/P1 | Aucune restauration d'exploitation testée ; pas de runbook/RTO/RPO | absence `deploy/`, `docs/` | Élevée |
| C5 | P1 | `update_prod.sh` : `cp db.sqlite3` en mode WAL peut être incohérent | `deploy/update_prod.sh:64-66` ; `settings.py:121-125` | Élevée |
| C6 | P1 | `update_prod.sh` continue sans sauvegarde si `pg_dump` absent | `deploy/update_prod.sh:54-63,84-89` | Élevée |
| C7 | P2 | `backups/` non ignoré par git → préflight bloque les exécutions suivantes | `deploy/update_prod.sh:25,42-47` ; `.gitignore:53` | Élevée |
| C8 | P1 | `.env` actif : `ALLOWED_HOSTS=*`, cookies non sécurisés, SSL off ; Docker utilise `.env`, pas `.env.production` | `.env:16-20` ; `docker-compose.yml:26-27` | Élevée (À ARBITRER) |
| C9 | P2 | Fallback `SECRET_KEY` non sûr ; JWT dépend du même secret | `settings.py:9,219-231` | Élevée |
| C10 | P2 | Endpoint de sauvegarde synchrone, sans quota/rétention/audit des échecs | `ctc_settings_views.py:65-79` | Élevée |
| C11 | P3 | Placeholders comptes/sauvegardes | `app.html:201-205` | Élevée |
| C12 | P3 | Poste 18 sans `drive` dans `st_allowed_views` alors que la doc l'attribue | `st_spaces.py:200-216` ; `NAVIGATION_CTC_WEB.md:262` | Élevée |
| C13 | P3 | Numérotation 18/19 contradictoire captures/matrice | `captures_ctc/INDEX.md:30-31` vs `st_matrix.py:34-35` | Élevée (À ARBITRER) |
| C14 | P2 | Pas de `check --deploy` en CI | `.github/workflows/ci.yml:14-24` | Élevée |

## 7. Permissions
- Actions paramètres protégées côté serveur (`can_admin_system`) (`ctc_settings_views.py:68-73,86-89`) ; notifications = adhésion CTC.
- Poste 17 (chef ST-P4) obtient aussi `can_admin_system` en Phoenix (TESTÉ `test_st_matrix_v3.py:37`) sans portée d'audit `system` → droit d'action sans contrôle correspondant (À ARBITRER).
- Console admin non rattachée au sous-rôle IT.
- `.env` actif affaiblit la sécurité de déploiement (C8).

## 8. Expérience utilisateur
Le SG-ITP peut sauvegarder et synchroniser le Drive, mais pas administrer les comptes par son rôle ; aucun registre d'incidents ni supervision ; la restauration n'est pas qualifiée comme procédure d'exploitation. Défauts concrets du script de déploiement et de la configuration d'environnement.

## 9. Recommandations
1. Séparer ou assumer explicitement `it_btc`/`it_sg_itp`.
2. Définir qui administre les comptes (rattacher le poste 18 au groupe console ou documenter).
3. Trancher l'environnement de prod (`.env.production` de référence, ALLOWED_HOSTS nominatif, HTTPS forcé ; Docker ne doit pas hériter du `.env` de dev).
4. Choisir la cible de continuité (SQLite local démo vs PostgreSQL sauvegardé/hors site/testé).
5. Remplacer `cp db.sqlite3` par `sqlite3 .backup`/`backup_phoenix`, arrêter le script si sauvegarde échouée ; ignorer `/backups/`.
6. Test de reprise réel (base complète, médias, démarrage Django, parcours connexion).
7. Runbook restauration (étapes, responsable, RTO/RPO, exercice périodique).
8. Planification + purge, quota, journalisation des échecs ; `check --deploy` en CI.
9. Aligner `st_allowed_views` Drive et la numérotation documentaire.

## 10. Verdict individuel
**Partiellement fonctionnel (continuité non démontrée).** Le socle de sauvegarde (copie cohérente, manifeste, vérification d'intégrité) et les garde-fous serveur existent, mais le périmètre affiché (comptes, registre d'incidents) n'est pas implémenté, la restauration n'est pas qualifiée comme procédure d'exploitation, et des défauts concrets affectent le script de déploiement et la configuration de sécurité.
