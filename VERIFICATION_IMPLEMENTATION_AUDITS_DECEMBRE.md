# Vérification de l'implémentation des audits — 11 décembre 2026

## Verdict et portée

**Les recommandations sont partiellement implémentées dans le code de référence du serveur. Leur activation complète en base et leur fonctionnement en production ne sont pas établis.** Plusieurs défauts anciens disposent maintenant de services et de tests de régression ; plusieurs modules restent incomplets. Copier les fichiers Markdown sur le serveur ne livre aucune fonctionnalité.

Précision de l'utilisateur pendant la vérification : **le serveur distant utilise le même code que le dépôt actuel**. Cette identité de code est retenue comme information fournie par l'utilisateur. Les constats de code portent donc sur cette version serveur ; les migrations de sa base, sa configuration et son exécution effective ne sont pas déduites de cette identité.

Référence locale examinée : `e35ba755`, avec modifications locales préexistantes, dont un module d'images normatives et sa migration `norms.0017`. L'audit initial n'a effectué aucun changement applicatif, migration, push ou déploiement. Les migrations ont ensuite été appliquées à la demande de l'utilisateur : voir section 4.

Sources : les deux rapports généraux multiagents/supervisé, les audits 15 améliorations, messagerie et parité, les rapports de décembre 01 à 08, puis les services, templates, tests et migrations actuels. La matrice ci-dessous rapproche les **21 familles AC** du rapport supervisé et les **15 améliorations**. Elle ne certifie pas individuellement chaque constat contenu dans les 105 rapports historiques, ni la parité Flutter, ni une recette visuelle des 19 postes.

Niveaux : **code présent** = chemin retrouvé ; **testé** = résultat de la campagne de ce jour indiqué dans la section validation ; **partiel** = un reste explicite ; **distant non vérifié** = aucune preuve de version, migration, configuration ou parcours sur le serveur.

## 1. Corrections des anomalies AC : rapprochement actuel

| Audit | État dans le code actuel | Preuves et reste à faire |
|---|---|---|
| AC-01 Confidentialité des contributions | Correction présente | `tests/test_completion_permissions.py`, `tests/test_confirmed_security_regressions.py` : représentation publique et revue réservée. Vérifier les routes déployées et le cache serveur. |
| AC-02 Validation légistique abusive | Correction présente | `api/v1/validation/views.py`, `tests/test_completion_permissions.py` : rôle, titulaire, phase, gel, circuit, refus du PATCH décisionnel. |
| AC-03 Deux introductions divergentes | Correction présente | `apps/governance/ctc_workflow.py:validate_intake`, tests des deux routes dans `test_completion_workflow.py`. |
| AC-04 Avis FEC périmé | Correction présente | `transmit_to_pilotage` relit les avis ; test du refus après approbation et de la suppression du jalon dérivé. |
| AC-05 Renvoi puis transmission | Correction présente | Refus tant que le dossier est retourné ; reprise dédiée dans `tests/test_ctc_p1_workflow.py`. |
| AC-06 Sortie partiellement persistée | Correction présente | Service transactionnel et test d'état macro incompatible sans sortie partielle, `test_completion_workflow.py`. |
| AC-07 Attribution ISO à SG | Correction présente | `ctc_workflow.initialize_reviews`, test d'attribution à ACGT. Les nominations/habilitations réelles restent à confirmer. |
| AC-08 Avis modifiables hors phase | Correction présente | Contrôle de phase, notes, dates et statuts explicites ; tests planificateur/scientifique. |
| AC-09 Lecteur sans action d'examen | Interface raccordée dans le code | `apps/governance/ctc_review_panel.py`, `templates/ctc/app/norme_read.html`, `components/review_workspace.html` : décision et relecture. Recette navigateur desktop/mobile à rejouer. |
| AC-10 Avis économique vide | Partiel | Le panneau impose un avis motivé. L'exhaustivité méthode, sources, hypothèses et données applicables reste à définir/recetter ; aucune formule officielle n'est déduite. |
| AC-11 Budget statique | Ancienne maquette remplacée | `financial_module.html`, `finance-workspace.js`, tests `test_completion_ged_finance.py` : écritures réelles, versions, contrôle indépendant, agrégats par devise. Cela ne livre pas tous les écrans financiers séparés. |
| AC-12 Communication / Comptes | Partiel | Communication inclut désormais `communication_workspace.html`, dispatch et centre de communication testables. La vue `accounts` reste une attente. SMTP réel et habilitations de production non vérifiés. |
| AC-13 SIG sans clôture | Correction présente | `tests/test_ctc_p1_workflow.py` : cartographe autorisé, preuve, transition. Migration `governance.0053` requise. |
| AC-14 Recherche GED sans rôle | Correction présente | Tests de refus sans rôle et de masquage d'un dossier hors file dans `test_completion_ged_finance.py`. |
| AC-15 Versions GED comptées comme doublons | Correction présente | Tests séparant versions licites et conflits entre dossiers, même fichier. |
| AC-16 Sauvegarde incomplète | Partiel | `phoenix_backup._storage_roots` inclut désormais plusieurs racines privées et vérifie les copies. `docker-compose.yml` ne monte encore que media/static pour web : persistance des autres racines à compléter. La commande de sauvegarde refuse PostgreSQL ; export/restauration PostgreSQL à organiser séparément. |
| AC-17 Vérifications supprimables avec Python -O | Correction présente | Vérifications explicites dans `phoenix_backup.py`, test sous Python optimisé dans `test_completion_backup.py`. |
| AC-18 Mandat et ancienne analyse juridique | Partiel confirmé par lecture | `ctc_workflow.record_action` fige le mandat pour ses actions. Le middleware général et les paramètres ne le font pas systématiquement. `st_legal.save_opinion` réutilise encore un avis RETURNED et remplace son analyse sans snapshot complet de l'ancien texte dans cette fonction. |
| AC-19 PV 400 / 404 | Contrat technique validé par test | `tests/test_post6_administration.py::test_pv_versions_freeze_on_submission_no_auto_approval` passe dans la campagne complémentaire ; cela ne remplace pas l'arbitrage du périmètre institutionnel. |
| AC-20 Motif mobile | Correction présente dans le code | `api/v1/mobile/ctc_views.py` refuse désormais un commentaire vide. Les tests mobiles existants couvrent rôle, gel et décision périmée ; pas de test dédié au motif vide identifié dans ce fichier. |
| AC-21 Contributions hors enquête | Correction présente | Tests des deux voies de création, phase LEGACY, dates d'ouverture/fermeture, `test_completion_permissions.py`. |

## 2. Les 15 améliorations

Le décompte ancien « 0/15 implémenté » est historique et ne décrit plus les services présents. Il ne faut pas le remplacer par « 15/15 terminé » : le déploiement et plusieurs parcours complets restent à prouver.

| Point | État actuel vérifié dans les sources | Ce qu'il faut encore livrer ou valider |
|---|---|---|
| 01 Affectation approuvée | `assignment_models.py`, `assignment_service.py`, tests demande/approbation distinctes | Migrations `governance.0054` et `experts.0009`, autorités et recette de l'interface de décision. |
| 02 Historique des affectations | Ancien/nouveau rattachement, dates, motif, preuve et travaux liés couverts par tests | Recette de consultation unifiée et reprise historique sans inventer d'actes passés. |
| 03 Espace expert agrégé | Endpoint `tasks/workspace` et tests de périmètre/contexte | Parcours réel multi-GT, visibilité des priorités, documents et destinataires. |
| 04 Codification commune | `apps/norms/codification.py`, modèles et tests dédiés | Migration `norms.0016`, règle officielle validée, autorité configurée et recette de bout en bout. |
| 05 Actes de reprise/abrogation/modification | Aucun modèle complet correspondant retrouvé dans `apps/norms/models.py` | Définir les actes, liens entre normes, dispositions impactées et validations ; développer modèle/API/interface/tests. |
| 06 Versionnage et indice normatif | Versions éditoriales présentes ; pas d'indice normatif complet identifié | Distinguer version éditoriale et révision normative ; rattacher cette dernière aux actes validés. |
| 07 Vente de normes | Pas de chaîne commerciale normative identifiée | Décisions prix/diffusion/taxes ; catalogue, commande, paiement vérifié, droit de téléchargement et remboursement. |
| 08 Simulation 14 étapes | Scénario, choix, score et test d'invariance présents | Charger le scénario approuvé et recetter ; rester séparé des données officielles. |
| 09 Code provisoire/officiel | États, séquence, contrôle de doublons et événements de codification présents | Même prérequis que 04 ; vérifier la renumérotation historique et l'interface avant clôture globale. |
| 10 Profil CTC complet | Des corrections de profil/référentiel existent | Elles ne prouvent pas un profil CTC complet : établir la liste des champs métier et recetter chaque rôle. |
| 11 Blocages/reprise | SIG, FEC, consolidation, validation et reprise couverts par tests dédiés | Migrations 0053 et validation.0003 ; recette institutionnelle du parcours complet. |
| 12 Mes normes | Workspace de tâches présent ; pas d'action dédiée `my_norms` retrouvée dans le ViewSet examiné | Inventaire par affectation officielle active, filtres/circuit, pagination et interface. |
| 13 Expert indépendant | Aucun statut complet identifié | Décision de nomination/accréditation, modèle de rattachement et permissions ; ne pas accorder de droit par simple champ de profil. |
| 14 Intégration externe | Intitulé encore indéterminé ; connecteurs existants distincts | Identifier source, licence, objectifs et contrat API avant développement. |
| 15 ACGT / veille ISO | Attribution ACGT et panneau de décision présents | Espace de veille autonome et indicateurs non démontrés ; confirmer les mandats et recetter les sources externes. |

## 3. Interface CTC : manques encore concrets

`templates/ctc/app/app.html` contient toujours **11 inclusions conditionnelles** de `space_module_placeholder.html` : plan de travail, livrables, alertes, pilotage des examens, cotisations/jetons, engagements/dépenses, états à confirmer, comptes, sauvegardes/incidents, formation, relations usagers.

Ce nombre n'est **pas** le nombre de modules visibles pour chaque utilisateur : leur rendu dépend du rôle et de `st_allowed_views`. Il ne signifie pas non plus que les services correspondants sont tous absents. Exemple : le registre `financial` est raccordé, tandis que les vues `expenses` et `statements` restent en attente. Les actions d'examen individuelles sont raccordées, tandis que le pilotage nominatif `exams` reste en attente.

### Contrôle après migrations sur les données actuelles

Six profils existants ont été utilisés pour rendre `/ctc/` avec le client Django **sur une copie isolée de la base migrée**, sans modifier leurs droits : **six réponses HTTP 200**. L'échantillon couvre quatre pôles historiques (numérique/SIG, analyse/scientifique, direction/assistant, logistique/communication) et deux profils ST v3 (documentation Pôle 2 et réception/assistant du ST).

Les quatre rendus historiques contiennent les 11 sections d'attente dans leur HTML ; cela ne prouve pas qu'elles sont toutes affichées ou accessibles dans la navigation. Le profil documentaire ST v3 affiche notamment GED, indexation, PTN et consolidation ; le profil de réception ST v3 affiche réception, travaux, demandes, dossiers, rapports et réunions. **Aucun composant d'attente n'est rendu dans ces deux derniers profils**. La coexistence des menus historiques et ST v3 est donc confirmée sur cet échantillon.

Preuve : [rendus après migrations](reports/audit_implementation_20261211/interface_apres_migrations.json). Après ces rendus, le reste des vues CTC a été raccordé (voir mise à jour ci-dessous). Les captures [desktop](reports/audit_implementation_20261211/ctc_planification_desktop.png) et [mobile](reports/audit_implementation_20261211/ctc_planification_mobile.png) montrent un aperçu représentatif du composant de planification avec données fictives : elles contrôlent son reflow et sa hiérarchie, pas une session navigateur connectée au service. Les 19 postes, les cinq espaces ST v3 et le comportement des API depuis un navigateur ne sont pas tous recettés.

### Mise à jour interface CTC — composants raccordés

Les vues planification, livrables et échéances interrogent le workspace de tâches existant, qui limite les résultats aux tâches attribuées au compte actif. Les alertes sont des échéances dérivées localement de ces tâches et n'envoient aucun rappel. Les examens affichent les revues attribuées au titulaire de rôle ; l'écran ne permet pas de réaffecter une personne. Les engagements/dépenses et états réutilisent le registre financier et son contrôle indépendant. Cotisations/jetons n'affichent que des agrégats historiques du service P3. Comptes est une vue en lecture seule de son propre accès. Sauvegarde appelle la commande serveur existante, réservée au rôle IT et limitée à SQLite.

Formation et relations usagers restent explicitement en préparation, car aucun service métier, flux de données et règles d'accès complets n'ont été identifiés. Il en va de même pour les incidents comme registre opérationnel, la restauration PostgreSQL, l'administration des comptes et le pilotage collectif/réattribution des examens. Ces capacités ne sont pas présentées comme livrées.

La première capture montrait une fausse barre de navigation ajoutée uniquement à la maquette ; elle a été retirée et les deux captures conservées ont été refaites. Le visuel est maintenant limité au composant, sans reproduire ou remplacer l'en-tête global de l'application.

## 4. Base configurée : état initial et migrations appliquées

**Suivi du 11 décembre 2026, après demande explicite d'application : les six migrations ci-dessous sont maintenant enregistrées `[X]` sur `/home/minato/project/db.sqlite3`, sans migration restante dans `showmigrations --plan`.** Sauvegarde SQLite cohérente et contrôlée avant intervention : `.local_backups/avant_migrations_20261211_023425/database.sqlite3`. Contrôle d'intégrité après intervention : `ok`.

Cinq migrations ont exécuté leurs opérations. `experts.0009_expert_requested_ctm_expert_requested_wg` a été réconciliée avec `--fake` uniquement après vérification des deux colonnes bigint nullables, relations et index déjà présents. La base portait l'ancien historique `experts.0009_expert_requested_affiliation` ; cet historique et les données ont été conservés. Les 177 experts et leurs valeurs d'affectation demandée ont été préservés. Aucun fichier de migration existant n'a été réécrit.

Preuve : [état après application](reports/audit_implementation_20261211/migrations_appliquees.json). Les constats ci-dessous décrivent **l'état initial avant cette intervention**.

`showmigrations --plan --settings=config.settings_test` consulte ici la base configurée pour ce dépôt ; l'identité du code ne prouve pas celle d'une autre base de production. Le contrôle de toutes les applications retrouve **six migrations non appliquées** :

- `norms.0016_normativecodingrule_normecoding_normecodingevent` ;
- `governance.0053_ctc_correction_resume_and_sig_evidence` ;
- `governance.0054_expertassignmentchange_and_more` ;
- `experts.0009_expert_requested_ctm_expert_requested_wg` ;
- `validation.0003_industrialconsultation_evidence` ;
- `norms.0017_normeimage`, ajout local préexistant distinct des audits.

Ne pas appliquer isolément une sélection en production sans examiner le graphe complet. Vérifier toutes les applications avec `showmigrations --plan` et `migrate --plan` sur la cible.

## 5. Plan d'implémentation des restes

| Lot | Modification concrète | Critère de clôture |
|---|---|---|
| A — Déployer le code déjà présent en recette | Figer le commit livré, sauvegarder base/fichiers, tester migrations et restauration sur copie, configurer les habilitations confirmées | Commit serveur identique, migrations appliquées, tests ciblés verts, parcours avec comptes fictifs enregistré. |
| B — Traçabilité résiduelle | Versionner les avis juridiques retournés ; figer mandat/poste/référence de nomination lors des actes sensibles, y compris paramètres | Ancien avis relisible après correction, auteur et habilitation historique conservés même après changement de mandat. |
| C — Exploitation | Volumes persistants pour chaque stockage réellement utilisé, sauvegarde cohérente SQLite/PostgreSQL, arrêt sur échec de sauvegarde, redémarrage vérifié | Recréation du service sans perte de pièce ; restauration isolée avec empreintes, relations et accès applicatifs contrôlés. |
| D — Planification | Brancher planning/livrables/alertes/exams sur tâches et examens existants ; réattribution contrôlée sans élargir les droits | Une échéance réelle produit une alerte, une réattribution autorisée change le titulaire, historique et refus hors périmètre vérifiés. |
| E — Pôles 3 et 4 | Réutiliser registre financier pour expenses/statements ; actions de comptes à mandat explicite ; incidents, formation et demandes usagers | Chaque entrée visible mène à une action persistée, autorisée, relisible ; aucune valeur fictive présentée comme donnée réelle. |
| F — Fonctions nouvelles | Actes juridiques/indices, Mes normes, ACGT, puis vente et expert indépendant après décisions requises | Modèles/migrations/API/UI et parcours acceptés séparément pour chaque module. |

## 6. Comment livrer sur le serveur

### Avant livraison

1. Le code cible est celui du dépôt actuel, selon confirmation de l'utilisateur. Pour exécuter la livraison, relever le chemin, le service et le moteur de base réels, `git rev-parse HEAD` et les migrations. Aucun accès distant séparé n'a été effectué ici.
2. Constituer une livraison examinée et commitée. Le worktree actuel contient d'autres travaux : ne pas lancer automatiquement un `git add .`, un stash ou une remise à zéro.
3. Restaurer une sauvegarde récente dans un environnement isolé et exécuter les migrations réelles, puis les tests et la recette SC-IT. Les mandats et règles de codification doivent venir des décisions approuvées du rapport 07.
4. Sauvegarder de façon cohérente la base et tous les stockages privés ; conserver la configuration secrète dans une sauvegarde d'exploitation protégée distincte, jamais dans Git.

### Commandes de vérification, dans le projet cible

```bash
git rev-parse HEAD
git status --short
./mon_env/bin/python manage.py check
./mon_env/bin/python manage.py check --deploy
./mon_env/bin/python manage.py showmigrations --plan
./mon_env/bin/python manage.py migrate --plan
```

Après sauvegarde/restauration vérifiée et livraison du commit approuvé : installer les dépendances de `requirements.txt`, exécuter `manage.py migrate --noinput`, `manage.py collectstatic --noinput`, puis redémarrer le service ASGI réellement configuré et ses workers. Vérifier ensuite `migrate --check`, `showmigrations --plan`, le commit, les journaux et les parcours via HTTPS.

```bash
# Sur la copie de recette d'abord, puis sur la cible après validation.
./mon_env/bin/python -m pip install -r requirements.txt
./mon_env/bin/python manage.py migrate --noinput
./mon_env/bin/python manage.py collectstatic --noinput
./mon_env/bin/python manage.py migrate --check
./mon_env/bin/python manage.py showmigrations --plan
```

Le redémarrage n'est pas fourni sous forme d'une commande inventée : systemd, Docker et PythonAnywhere exigent chacun le service ou l'application effectivement configuré. Relever cette commande sur la cible avant la fenêtre de livraison. Pour les réunions, vérifier que la cible sert bien ASGI/WebSockets, avec LiveKit et le proxy adaptés.

Le script `deploy/update_prod.sh` existe, mais doit être renforcé avant utilisation pour cette livraison : il peut continuer si `pg_dump` manque, copie SQLite avec `cp` malgré WAL, ne sauvegarde pas les stockages privés et annonce la fin même sans `RESTART_CMD`. La commande `backup_phoenix` utilise une copie SQLite et une vérification des fichiers plus complètes, mais ne remplace pas la recette de reprise applicative et ne prend pas en charge PostgreSQL.

Après redémarrage, contrôler : connexion par rôle, refus d'accès direct, transfert approuvé, codification avec règle validée, réception/GED/examens/SIG/FEC/consolidation/transmission, documents privés, communication et réunions. L'audio, la caméra, le chat et la reprise réseau nécessitent des clients distants et la configuration LiveKit réelle. Un test mocké ne les certifie pas.

### Retour arrière

Conserver le commit précédent et une sauvegarde cohérente pré-migration. Répéter le retour arrière sur copie ; un retour de code seul ne garantit pas sa compatibilité avec le schéma migré. Restaurer la base et les fichiers ensemble si nécessaire, avec arrêt contrôlé des écritures.

## 7. Validation de cette vérification

- `manage.py check --settings=config.settings_test` : aucune erreur.
- `manage.py makemigrations --check --dry-run --settings=config.settings_test` : aucune dérive de modèle détectée.
- Deux campagnes pytest ciblées ont réussi avec migrations réelles sur deux bases SQLite neuves et distinctes dans `/tmp`, sans `--no-migrations`. Cela vérifie l'installation du schéma pour les tests ; cela ne vérifie pas la migration des données réelles, ni la restauration d'une sauvegarde de production.

| Campagne | Couverture ciblée | Résultat du 11 décembre |
|---|---|---|
| Principale | Permissions, transitions CTC, GED/finance, sauvegarde, dispatch, régressions sécurité, affectations, codification, workspace expert, SIG/FEC/reprise, profil, organisation, supervision historique, simulation | **128 réussis, 0 échec, 0 erreur, 0 ignoré** |
| Complémentaire | Dispatch et centre de communication, Poste 6/PV, demandes CTC mobiles, supervision CTC | **39 réussis, 0 échec, 0 erreur, 0 ignoré** |

Les deux campagnes se chevauchent sur quatre cas de dispatch : **163 cas distincts validés**, et non 167 cas distincts. Chaque campagne émet uniquement un avertissement de dépréciation ReportLab (`ast.NameConstant`).

Preuves conservées : [résumé JSON](reports/audit_implementation_20261211/validation.json), [journal principal](reports/audit_implementation_20261211/principale.log), [JUnit principal](reports/audit_implementation_20261211/principale.xml), [journal complémentaire](reports/audit_implementation_20261211/complementaire.log), [JUnit complémentaire](reports/audit_implementation_20261211/complementaire.xml).

Ce résultat valide les contrats exercés, pas tous les modules du corpus historique. Les anciens nombres de tests (notamment 824) restent des résultats historiques : la suite complète et les E2E n'ont pas été rejoués ici. Aucune recette navigateur, caméra/micro, SMTP réel ou configuration serveur distant n'est certifiée par ces campagnes.
