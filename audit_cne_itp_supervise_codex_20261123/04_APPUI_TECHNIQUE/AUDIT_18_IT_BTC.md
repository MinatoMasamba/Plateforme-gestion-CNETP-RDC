# AUDIT 18 — Administrateur technique BTC (`it_btc`)

Mission spécialisée indépendante du 23 novembre 2026, lecture seule. Révision du code examinée : e610a29d. Aucun service, sauvegarde réelle, restauration, installation ou test autonome exécuté par cet agent. Les preuves **TESTÉ** ci-dessous proviennent explicitement du directeur ; aucun rendu navigateur n'a été consulté ici (**VISIBLE** non obtenu).

## 1. Identification

- Mission 18, sous-rôle historique `it_btc`, Pôle 4 « Bureau d'appui technique et numérique ». Résolution `IT_ADMIN` + acronyme BTC : `web/ctc_views.py:80-84` ; capacité historique `can_admin_system` : ligne 349.
- Ce numéro de mission n'est pas celui d'un poste ST v3. `it_btc` est un alias de pôle hors des 19 lignes `POSTS` ; ST-V3-18 porte `it_sg_itp` (`apps/governance/st_matrix.py:34,40`). Cela ne crée aucun mandat et ne prouve aucun défaut institutionnel.
- Modules : `phoenix_backup.py`, `web/ctc_settings_views.py`, paramètres CTC, `deploy/update_prod.sh`, `docker-compose.yml`, paramètres de stockage/journalisation, permissions de console et administration Phoenix.

## 2. Mission professionnelle

Préserver les données et pièces, vérifier les sauvegardes, préparer une reprise qualifiée, suivre disponibilité et incidents, intervenir seulement dans les habilitations techniques confirmées. Le Guide du formateur V3, 29/10/2026, D.7 p.9, distingue déjà la restitution de contrôle d'une reprise complète de l'application. La création d'une copie ne suffit donc pas à certifier continuité et restauration en production.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve | Limite de la preuve |
|---|---|---|
| Sauvegarde SQLite cohérente | **CODE**, API SQLite `backup`, source en lecture seule, copie de la base entière : `apps/governance/phoenix_backup.py:40-52` | Tous les fichiers externes ne sont pas inclus ; ce n'est pas une restauration applicative |
| Archive médias/Phoenix et empreintes | **CODE**, `MEDIA_ROOT` et `.phoenix_documents`, archive, SHA256 : lignes 53-65,76-85 | Liste explicite de deux racines ; pas une découverte de tous les stockages |
| Restitution de contrôle | **CODE**, copie SQLite de contrôle, intégrité, clés étrangères, manifeste historique et extraction des fichiers : lignes 66-79 | Manifeste ciblé sur 16 tables, pas contrôle métier complet ; la base copiée contient cependant toutes les tables |
| Protection locale des sauvegardes | **CODE**, parent créé en 0700, base/archive/manifeste en 0600 : lignes 45-46,52,65,72,85 | Droits effectifs d'un hébergement, ACL, copies hors serveur : **NON TESTÉ** |
| Déclenchement web et refus hors capacité | **CODE**, session requise et `can_admin_system` contrôlé serveur ; PostgreSQL renvoie 503 : `web/ctc_settings_views.py:64-79` | Refus PostgreSQL explicite, pas une sauvegarde PostgreSQL défaillante silencieuse |
| Préférences/activation Drive | **CODE**, validation de payload, contrôle de capacité, configuration exigée, audit et rattrapage : même fichier 45-61,86-111 | Aucune activation ni connexion Drive réelle pendant l'audit |
| Tests sauvegarde/paramètres | **TESTÉ — directeur**, 8 cas réussis dans `06_PREUVES/RESULTATS_TESTS/suite_ciblee.xml` : un test `tests/test_phoenix_backup.py` et sept `CTCSettingsTests` | Sauvegarde synthétique `tmp_path`, paramètres largement mockés ; suite globale 139 réussites/1 échec PV distinct |
| Séparation des accès administratifs | **CODE**, console via groupe explicite/superuser (`apps/dashboard/console_permissions.py:28-44`), référentiel Phoenix administrativement non modifiable (`phoenix_admin.py:15-26,110-113`) | Le sous-rôle IT n'accorde pas automatiquement la console ; restriction légitime |

## 4. Fonctionnalités manquantes ou insuffisantes

| Besoin professionnel et source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Sauvegarde de toutes les pièces nécessaires à la reprise ; libellé produit « Sauvegarde globale » | Inventaire des racines privées, archive et vérification de chaque racine utilisée | **CODE** : fonction limitée à médias/Phoenix. `.report_documents` est un stockage réel (`apps/reporting/models.py:13,90`), `private_advisory` aussi (`apps/governance/advisory_models.py:14-21,88`), enregistrements privés configurables (`config/settings.py:387`) | Une reprise fondée exclusivement sur ce lot peut conserver les lignes DB mais perdre les fichiers des autres stockages. Présence de fichiers concernés en production : **NON TESTÉ** |
| Reprise complète, Guide D.7 p.9 | Procédure bornée, destination isolée, démarrage, contrôles de comptes/pièces/services, preuve datée et objectifs RTO/RPO | **NON TESTÉ** : contrôle automatique réel, mais aucun exercice complet actuel effectué. Des documents historiques mentionnent des restitutions isolées (`docs/migration_organisation/IMPLEMENTATION_PHOENIX.md:77-86`) | La capacité de reprise reste à qualifier ; ne pas écrire « jamais restauré » ou « aucune documentation de sauvegarde » |
| Suivi exploitation annoncé dans les menus | Registre des sauvegardes/tests/incidents, état exploitable | **INDISPONIBLE** sur les écrans dédiés : placeholders `templates/ctc/app/app.html:201-205` | L'IT dépend des procédures et journaux externes. Ce n'est pas absence de toute console d'administration |
| Planification/rétention/copiedistant | Politique explicite, contrôle des échecs et espace disque | **CODE** : aucune tâche de sauvegarde dans `config/settings.py:337-350`, aucune purge dans `prepare_backup` | Besoin opérationnel à définir et implémenter ; politique d'exploitation externe **NON TESTÉ** |
| Supervision applicative et rotation | Contrôles santé web/worker, rotation bornée | **CODE** : healthchecks DB/Redis présents, pas de healthcheck propre web/Celery dans `docker-compose.yml:24-95` ; `logging.FileHandler` simple (`settings.py:422-436`) | Détection des blocages et maîtrise du volume de logs à organiser ; ne pas dire « aucun healthcheck » |

## 5. Problèmes d'interface

- **CODE** : succès « Sauvegarde créée et restauration vérifiée » et `restore_verified=True` (`ctc_settings_views.py:78-79`) décrivent une restitution de contrôle. Le Guide D.7 apporte la nuance, mais le message seul ne la présente pas. Reformuler ou exposer le périmètre vérifié.
- **CODE** : le bouton est désactivé pendant la requête et les erreurs sont affichées (`parametres_module.html:110-120`), mais ni emplacement, ni date, ni taille, ni empreinte ne sont rendus au succès.
- **CODE** : panneau PostgreSQL honnêtement indisponible (`parametres_module.html:39-42`). L'absence du bouton dans ce mode est cohérente avec le service proposé.
- Le vieux `console_admin_systeme.html` n'a aucun inclusion active retrouvée ; ses valeurs factices ne sont donc pas qualifiées **VISIBLE** ni présentées comme des données réellement servies.
- Lisibilité, mobile, navigation du poste BTC et durée perceptible d'une sauvegarde volumineuse : **NON TESTÉ** par cet agent.

## 6. Bugs et incohérences

| ID | Observation et reproduction proposée | Preuve | Gravité / confiance |
|---|---|---|---|
| A18-01 | Vérifications exprimées par `assert`, supprimées si Python utilise `-O`/`PYTHONOPTIMIZE`, alors que le résultat reste `restore_verified=True`. Examiner compilation optimisée puis exécuter uniquement sur jeu synthétique | `phoenix_backup.py:69-71,77,79-82` | **P1 conditionnel**, élevé sur **CODE** ; mode optimisé réel **NON TESTÉ** |
| A18-02 | Lot « global » omet des stockages applicatifs privés. Sur instance isolée, créer une pièce de rapport et un avis avec pièce puis vérifier qu'ils n'apparaissent pas dans l'archive | Fonction lignes 53-64 ; stockages cités §4 | **P1 conditionnel** pour une reprise de ces pièces ; élevé sur **CODE**, présence/impact réels **NON TESTÉ** |
| A18-03 | Déploiement Docker ne déclare aucun volume pour les pièces privées Phoenix/rapports/avis ; les volumes web déclarés sont médias/statiques. Recréer un conteneur fictif et vérifier persistance avant adoption de cette procédure | `docker-compose.yml:43-45,67-68,97-100` ; racines privées §4 | **P1 conditionnel** si ce compose est utilisé avec ces pièces ; élevé sur **CODE**, déploiement réel **NON TESTÉ** |
| A18-04 | Script de mise à jour continue si `pg_dump` manque ; SQLite est copié par `cp` sans garantie WAL/écritures concurrentes, seul fichier par défaut détecté. Les fichiers externes ne sont pas archivés par ce script | `deploy/update_prod.sh:53-69,83-89` | **P1 conditionnel** avant migration sans sauvegarde suffisante ; élevé sur **CODE**, aucun lancement du script |
| A18-05 | Exceptions de sauvegarde renvoyées génériquement sans journal d'échec explicite ; aucun audit d'échec. Simuler erreur stockage dans un test isolé | `ctc_settings_views.py:74-78` | **P2**, élevé sur **CODE** |
| A18-06 | Copies de contrôle et lots restent sur disque, sans rétention. Pas de fuite publique démontrée : parent du lot est privé 0700 | `phoenix_backup.py:45-46,66-85` | **P2** pour capacité/maintenance, élevé sur **CODE** ; pas P1 de confidentialité automatique |
| A18-07 | Journal fichier sans rotation applicative et absence de registre d'exploitation dans l'écran prévu | `config/settings.py:422-436` ; `app.html:204-205` | **P2**, élevé sur **CODE** ; rotation système extérieure **NON TESTÉ** |

Autres arbitrages : chef P4 autorisé par capacité de mandat, sous-rôle IT seul dans le mapping historique (`st_matrix.py:90` vs `ctc_views.py:349`). Les régimes diffèrent volontairement ; ce n'est pas une incohérence de sécurité prouvée. La position `it_btc` hors matrice ST v3 ne justifie pas la création automatique d'un poste ou d'un droit.

## 7. Permissions

Les POST sauvegarde/Drive imposent la capacité côté serveur ; la présence d'un bouton n'est pas l'unique barrière. Les refus hors capacité sont légitimes, avec couverture centrale mockée. La console requiert un groupe administratif explicite ou superuser ; le rôle CTC IT n'est pas une autorisation à gérer tous les comptes, changer le serveur ou publier l'App Store. Ne pas ouvrir ces droits par simple équivalence de titre. L'administration Phoenix en lecture seule ne signifie pas que tout Django admin est en lecture seule. Les réglages serveur effectifs, les sauvegardes de production, leurs ACL et le transport hors serveur restent **NON TESTÉ**.

## 8. Expérience utilisateur et cinq cas professionnels

| Cas | Analyse et couverture |
|---|---|
| Normal : lancer une copie SQLite | **CODE** et **TESTÉ directeur** sur copie synthétique ; aucun backup réel lancé par cet agent, rendu/volume réels **NON TESTÉ** |
| Donnée manquante : Drive non configuré ou stockage absent | 503 pour activation sans configuration **CODE** ; dossier privé absent est ignoré par l'archive, donc inventaire préalable nécessaire |
| Action interdite : membre CTC sans capacité IT | 403 **CODE**, refus couvert par test central mocké ; interdiction légitime |
| Erreur plausible : disque plein, fichier illisible, intégrité erronée | Retour 500 générique **CODE** ; corruption/incident réel **NON TESTÉ** ; contrôles par assert à durcir |
| Retour/correction : repartir après un échec ou restaurer un lot | Nouvelle sauvegarde possible **CODE** ; lot incomplet non nettoyé automatiquement ; reprise applicative complète **NON TESTÉ** |

L'utilisateur dispose d'actions techniques réelles dans Paramètres, mais d'aucune preuve UI suffisante de la dernière reprise complète, ni d'un registre d'incidents utilisable dans le module annoncé. Le poste est opérationnel pour certaines tâches, pas pour une continuité certifiée de bout en bout.

## 9. Recommandations sans modification du code

1. Remplacer les assertions critiques par des contrôles exécutés en tous modes ; conserver causes, audit d'échec et périmètre exact de vérification.
2. Inventorier tous les stockages utilisés et inclure leurs pièces dans les sauvegardes ; tester aussi la persistance privée en conteneur. Préserver l'isolement et les permissions existantes.
3. Bloquer le déploiement si aucune sauvegarde cohérente valide n'existe ; supporter SQLite via API de sauvegarde et PostgreSQL via procédure dédiée, avec fichiers et contrôle de reprise.
4. Documenter et exercer la reprise complète en environnement isolé ; distinguer cette preuve du contrôle de copie déjà réel et testé.
5. Ajouter registre, rétention, rotation, copie distante et supervision selon une politique approuvée. Ne pas transformer une évolution de supervision en attribution automatique de droits administratifs.
6. Clarifier le message utilisateur et le statut institutionnel du rôle BTC, sans fusionner les trois référentiels.

## 10. Verdict individuel

**Partiellement fonctionnel.** La sauvegarde SQLite, son contrôle de copie, les paramètres et les refus serveur sont réels ; les tests centraux ciblés apportent une preuve limitée et explicitement synthétique. Le périmètre de fichiers est incomplet pour une reprise globale, des garanties de vérification dépendent des assertions Python, et la persistance privée du compose ainsi que la sauvegarde pré-déploiement nécessitent une qualification. Le registre d'exploitation annoncé reste indisponible. Aucune restauration applicative complète actuelle, production PostgreSQL, disponibilité de services ou UI du poste n'est certifiée par ce rapport.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `it_btc` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/18_it_btc_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/18_it_btc_mobile.png). Ceci ne recettait pas les cinq cas métier complets.
