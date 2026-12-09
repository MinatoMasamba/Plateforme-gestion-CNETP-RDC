# AUDIT 19 — Administrateur technique SG-ITP (`it_sg_itp`)

Révision indépendante du 23/11/2026. Audit en lecture seule du code ; aucun test, sauvegarde, restauration, changement de compte ou service exécuté par cet agent. Les résultats **TESTÉ** cités sont ceux du directeur, vérifiés dans son XML. Aucun constat **VISIBLE** : aucun navigateur exécuté par cet agent. Aucun fichier `.env` lu.

## 1. Identification
- Mission 19, sous-rôle historique `it_sg_itp`, pôle historique Appui technique et numérique. Dans la matrice ST v3, le poste ST-V3-18 relève de ST-P4 (`apps/governance/st_matrix.py:34`). Ce numéro de poste n'est pas le numéro de mission.
- Trois référentiels distincts : 19 sous-rôles historiques ; 19 postes nominatifs ST v3 ; référentiel institutionnel Phoenix de 24 postes. Aucun mandat déduit d'une personne ou structure.
- Modules : `phoenix_runtime.py`, `st_matrix.py`, `st_spaces.py`, `st_permissions.py`, `web/ctc_views.py`, `web/ctc_settings_views.py`, `phoenix_backup.py`, console d'administration, paramètres, `deploy/update_prod.sh`.

## 2. Mission professionnelle
Le Guide du formateur CNE-ITP V3 du 29/10/2026, G19 p.44, demande de contrôler périmètre, intégrité, fichiers, droits et démarrage sur une destination de formation, puis de remettre un compte rendu de reprise et un ticket technique à l'exploitation et à la coordination. D.7 p.9 et E12 p.23 distinguent contrôle automatique de copie et reprise applicative complète. La fiche n'autorise ni écrasement de production ni diffusion de secrets. Le produit annonce également comptes, sauvegardes et incidents (`st_spaces.py:237`).

## 3. Fonctionnalités constatées

| Fonction | Niveau et preuve |
|---|---|
| Résolution d'un mandat ST actif, de la version sélectionnée, avec dates et capacité ORGANISATION | **CODE**, `phoenix_runtime.py:29-33,50-68`. Une politique ST peut sélectionner sa version sans basculer toute l'organisation. |
| Capacité `can_admin_system` pour ST18 et chef ST-P4 ; repli historique IT_ADMIN hors BTC vers SG-ITP | **CODE**, `st_matrix.py:90`, `ctc_views.py:80-84,132-138,349,487-488`. |
| Contrôle serveur de la sauvegarde et du réglage Drive ; 403 sans capacité, 503 si service non configuré/moteur non pris en charge | **CODE**, `ctc_settings_views.py:68-79,86-111`. **TESTÉ**, directeur : cas de refus et résultat simulé de sauvegarde/Drive dans `suite_ciblee.xml` ; pas essai réel de service externe. |
| Sauvegarde SQLite cohérente, archive médias et pièces Phoenix, empreintes, réouverture de copie, contrôles SQLite et fichiers | **CODE**, `phoenix_backup.py:40-86`. **TESTÉ**, directeur : `test_backup_restores_private_phoenix_documents`, jeu synthétique `tmp_path`, pas reprise de la plateforme complète. |
| Capacités du poste 18 et des autres postes de la matrice | **TESTÉ**, directeur : `test_confirmed_post_controls_capabilities_independently_of_structure[18]` et cas 17, `suite_ciblee.xml`. |
| Traçabilité ST et personnelle réelle | **CODE**, `ctc_experts.py:171-207`, `st_permissions.py:60-76`. `JournalMigration` contient un mandat pour les opérations ST (`st_operations.py:227-230`). Les co-chefs 13/14 peuvent lire les événements journalisés sous mandat ST18 (`st_permissions.py:74-75`). |
| Console d'administration distincte et réelle | **CODE**, `apps/dashboard/console_permissions.py:28-44` : utilisateur actif superuser ou groupe console ; le seul sous-rôle ST18 ne donne pas ce droit. Aucun élargissement automatique proposé. |

La suite centrale porte sur 140 tests : 139 réussis et 1 échec concernant un PV (400 attendu/404 reçu). Les cas de sauvegarde et paramètres cités réussissent ; cette suite ne certifie ni exploitation de production ni restauration complète.

## 4. Fonctionnalités manquantes ou insuffisantes

| Besoin et source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Interventions comptes/incidents, promesse du poste `st_spaces.py:237` | File d'interventions, résultat et historique exploitables | **INDISPONIBLE** dans l'espace ST : `accounts`/`backups` sont des placeholders explicites (`app.html:201-205`) | L'administrateur doit utiliser une procédure extérieure ou une console séparément habilitée. |
| Reprise applicative, G19 p.44 | Procédure approuvée, démarrage isolé, accès et dossier témoin contrôlés | **NON TESTÉ**. Le code ne fait que reconstituer et vérifier des copies (`phoenix_backup.py:66-79`). Les documents historiques décrivent des contrôles antérieurs, pas une recette actuelle de toute l'application | La continuité actuelle ne peut être certifiée. |
| Contrôle croisé des sauvegardes/Drive | Consulter l'acte de l'autre administrateur dans le canal d'exploitation convenu | `_audit()` crée bien un AuditLog, mais sans `scope` (`ctc_settings_views.py:26-32`) ; la lecture croisée filtre `st/st_pole/system` (`ctc_experts.py:184-189`) | **CODE** : ces actes ne rejoignent pas automatiquement ce canal ; l'auteur les garde dans son historique personnel. Ne signifie pas que tout le journal ST est vide. |
| Plan de sauvegarde PostgreSQL, rétention et reprise | Procédure adaptée à la cible effectivement exploitée | Web SQLite uniquement (`ctc_settings_views.py:72-73`) ; aucune tâche de sauvegarde dans le programme Celery lu (`settings.py:337-350`) | **À ARBITRER** selon la cible et les procédures d'exploitation externes ; leur absence dans ce programme ne prouve pas absence d'un outil administrateur externe. |

## 5. Problèmes d'interface
- **CODE** : le menu propose Comptes et accès, Sauvegardes et incidents (`st_spaces.py:178-181`), mais les modules annoncent un développement futur (`app.html:201-205`). Ce sont des limites affichées, pas de fausses données.
- **CODE** : le message serveur « restauration vérifiée » (`ctc_settings_views.py:79`) ne précise pas qu'il s'agit d'une restitution de contrôle ; le guide distingue déjà correctement les deux niveaux.
- **CODE** : paramètres ne restitue que le message de l'opération (`parametres_module.html:110-120`), sans registre consultable ni état de reprise complète.
- **NON TESTÉ** : lisibilité mobile, thème, durée réelle, confirmation et accessibilité au clavier. `drive` n'est pas dans les vues ST18 autorisées, mais l'activation Drive reste proposée depuis Paramètres : cette différence ne rend pas l'intégration entière inaccessible (`st_spaces.py:200-216`, `parametres_module.html:49-61`).

## 6. Bugs et incohérences

| ID | Module, reproduction et comportement | Niveau / gravité / confiance | Recommandation |
|---|---|---|---|
| A19-01 | Exécuter une sauvegarde/activation Drive par un administrateur puis consulter l'audit croisé depuis un autre poste autorisé : `_audit` ne fournit aucun scope compatible avec le filtre. Le journal personnel reste disponible. | **CODE**, P2, élevé sur raccordement ; scénario en base peuplée **NON TESTÉ**. `ctc_settings_views.py:26-32`, `ctc_experts.py:184-206` | Définir la portée de ces actes, conserver auteur/mandat et vérifier la lecture croisée. |
| A19-02 | Contrôles du backup exprimés avec `assert` : sous optimisation Python les contrôles concernés ne sont pas exécutés, alors que le manifeste et la réponse annoncent vérification. | **CODE**, P1 conditionnel, élevé ; exécution sous `-O` **NON TESTÉ**. `phoenix_backup.py:69-79,81`, `ctc_settings_views.py:78-79` | Exceptions explicites et test du résultat des contrôles. Même anomalie que mission18, à dédupliquer. |
| A19-03 | Script de déploiement en SQLite : copie simple `cp` d'une base en cours d'usage ; en PostgreSQL, avertissement puis poursuite si `pg_dump` absent. | **CODE**, P1 conditionnel au contexte d'exécution, moyen sur impact ; reproduction **NON TESTÉE**. `deploy/update_prod.sh:54-68,84-85` | Exiger une sauvegarde cohérente réussie avant migration et documenter la restauration. Même famille mission18. |
| A19-04 | Compte/incident promis mais sans parcours ST raccordé ; ouvrir les deux modules mène au placeholder selon le gabarit. | **INDISPONIBLE**, P2, élevé sur code ; rendu **NON TESTÉ**. `app.html:201-205`, `st_spaces.py:237` | Définir périmètre des interventions et circuit contrôlé, ou expliquer l'outil extérieur utilisé. |

Aucun P0 démontré. L'absence de test de reprise interdit une certification ; elle ne constitue pas à elle seule la preuve d'une panne ou exposition critique. Les valeurs effectives de sécurité/HTTPS de production ne sont pas vérifiées et aucune conclusion n'est tirée d'un `.env` local.

## 7. Permissions

| Aspect | `it_sg_itp` ST18 | `it_btc` historique | Conclusion |
|---|---|---|---|
| Sauvegarde et Drive | Capacité via mandat ST18, ou repli IT_ADMIN hors BTC | Capacité IT_ADMIN + BTC | Même capacité d'action **CODE** ; aucune règle source n'impose des droits distincts, donc pas bug automatique. |
| Poste dans la matrice ST v3 | ST-V3-18 | Aucun poste `POSTS`, alias de pôle seulement (`st_matrix.py:34,40`) | **À ARBITRER** pour couverture institutionnelle, sans attribution implicite. |
| Navigation | Espace ST-P4, comptes/backups/travaux, paramètres | Navigation historique | Différence réelle ; ne pas annoncer égalité totale des interfaces. |
| Audit | `JournalMigration` selon mandat + historique personnel + scope croisé prévu | Journal historique ctc/ctm en l'absence de capacités ST | Différence réelle (`ctc_experts.py:168-221`) ; l'audit ST n'est pas globalement vide. |
| Console d'administration | Autorisation séparée requise | Même règle séparée | Refus légitime sans groupe/superuser ; ne pas auto-attribuer ce groupe. |

La capacité du chef ST-P4 à sauvegarder n'est pas contradictoire par elle-même avec son absence de scope `system` : ses journaux ST et les contrôles des co-chefs existent. Le périmètre de contrôle des actes `CTCSettings` reste A19-01. Une suppléance ou un contrôle à deux personnes doit être officiellement défini avant d'en faire une exigence informatique.

## 8. Expérience utilisateur et cinq cas professionnels

| Cas | Vérification et limite |
|---|---|
| Normal | Sauvegarde SQLite et réponse web couvertes par code + tests synthétiques/directeur ; aucune reprise globale actuelle. |
| Donnée manquante | Drive non configuré → 503 prévu ; PostgreSQL sans routine → 503 prévu. **CODE**, refus explicites et légitimes. |
| Non autorisé | Sauvegarde et Drive sans capacité → 403, **TESTÉ** par directeur avec contexte simulé ; console refusée sans droit distinct, **CODE**. |
| Erreur plausible | Exception de sauvegarde → message 500 générique ; aucun audit d'échec explicite dans cette vue (`ctc_settings_views.py:74-79`). **CODE**, cause détaillée côté opérateur non établie. |
| Retour/correction | Reprise sur destination isolée puis compte rendu selon G19 ; **NON TESTÉ** faute d'exercice complet et procédure approuvée exécutée pendant cette mission. |

Le titulaire dispose de commandes réelles limitées mais pas d'un registre d'exploitation dans son espace. Les journaux et la console séparée offrent des voies partielles ; leur configuration et usage quotidien effectifs restent **NON TESTÉ**. Performances perceptibles et ergonomie professionnelle exigent une observation réelle.

## 9. Recommandations sans correction
1. Qualifier la sortie automatique comme contrôle d'intégrité/restitution de copie et réserver la validation de reprise complète à l'exercice G19 daté.
2. Préparer une procédure de reprise isolée couvrant base, tous les stockages privés pertinents, configuration, démarrage, connexion et dossier témoin ; fixer les objectifs de continuité avec l'exploitant.
3. Raccorder les événements sauvegarde/Drive au canal de contrôle voulu, avec mandat et résultat succès/échec, sans exposer de chemins d'infrastructure inutiles.
4. Recetter les gardes du script de déploiement et les contrôles de backup ; dédupliquer les corrections avec mission18.
5. Livrer les interventions/registre ST ou désigner explicitement l'outil extérieur ; maintenir une habilitation distincte et confirmée pour la console.
6. Définir remplacement et responsabilités de contrôle sans déduire une habilitation de l'appartenance au pôle ou d'un nom de poste.

## 10. Verdict individuel
**Partiellement fonctionnel.** Les capacités serveur, le contrôle de copie SQLite et les journaux ST existent ; plusieurs contrats synthétiques réussissent dans la suite du directeur. Les écrans centraux comptes/incidents restent indisponibles dans le ST, le contrôle croisé des actes paramètres n'est pas raccordé au scope annoncé, et la reprise applicative complète demandée par G19 n'a pas été vérifiée. Aucun verdict de continuité de production ni de restauration autonome n'est délivré.

Preuves centrales consultées : `06_PREUVES/RESULTATS_TESTS/suite_ciblee.xml` (140 cas, 139 réussis, 1 échec PV distinct). Les numéros et chemins source renvoient à la révision locale inspectée ; le directeur doit confronter les captures et compléments de sa propre campagne avant consolidation.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `it_sg_itp` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/19_it_sg_itp_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/19_it_sg_itp_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `accounts` du poste fictif ST18, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.
