# GT sans statut — modification et vérification

Instruction utilisateur : « retire le statut de GT ; pas besoin de statut sur le GT ».

## Résultat

Le champ `GroupeCible.status` a été retiré du modèle et de la base locale `db.sqlite3` par la migration additive à l’historique `governance.0044_remove_gt_status`. Les 35 GT existants conservent leurs identifiants, codes, intitulés, missions, activités, sources et sous-commissions. Les mandats sont conservés.

Les anciennes valeurs ont été archivées, une par GT, dans `JournalMigration` sous l’opération `REMOVE_GT_STATUS`. Les traces de la confirmation précédente restent intactes ; elles documentent un état antérieur et ne régissent plus le fonctionnement actuel. La migration inverse restaure les valeurs archivées. L’aller-retour a été exécuté sur une copie SQLite isolée avant application locale.

La suppression concerne tous les GT du catalogue existant, y compris les cinq entrées historiques du tome 4. Elle ne crée pas de nouveaux groupes, ne renomme pas ces entrées et ne vaut pas décision officielle sur leur définition.

## Code et interfaces

- Réception du poste 6 : sélection d’un groupe de la SC, sans confirmation ni blocage lié à un statut du GT.
- Phoenix : retrait du statut du GT dans les conditions de création de dossier, nomination, correspondance et préparation de mise en service. Le moteur Phoenix reste distinct du circuit historique.
- Envois institutionnels : ciblage du groupe sans statut propre ; SC, version et destinataires autorisés restent contrôlés.
- API organisation, configuration, réception et organisation mobile : aucun champ `status` dans les objets GT.
- Formulaires et listes d’organisation : champ, colonne, badge et résumé de statut du GT retirés. Le débordement du sélecteur de SC dans le formulaire mobile a également été corrigé.
- Statistiques, rapports et outils IA : aucun statut de GT fabriqué ou affiché.

Les états des SC, mandats, habilitations, normes, circuits et décisions sont conservés. Un GT reste obligatoirement rattaché à sa SC. Les contrôles d’origine, d’expéditeur mandaté, de vote, de pièces et de permissions continuent à s’appliquer.

## Vérification

| Contrôle | Résultat | Preuve |
|---|---|---|
| Schéma Django et SQLite sans statut GT | PASS | `verification_base.json` |
| 35 GT et leurs contenus préservés | PASS | Comparaison avant/après, `avant.json`, `verification_base.json` |
| 35 anciennes valeurs archivées | PASS | `JournalMigration`, opération `REMOVE_GT_STATUS` |
| Retour arrière de migration | PASS | `migration_aller_retour.log` |
| Vérification Django | PASS | `django-check.log` |
| Absence de migration manquante | PASS | `migrations-check.log` |
| Ruff et syntaxe JavaScript | PASS | `ruff.log`, `node --check` |
| Réception complète sans statut GT | PASS sur le périmètre testé | Desktop, tablette, mobile sur copie isolée ; accusé PDF 200, notification interne, cinq événements d’audit par réception ; `parcours_reception/parcours_navigateur.json` |
| Formulaire de réception réel | PASS | Catalogue de 35 GT sans statut, sélection SC-IT desktop/mobile ; `verification_interface.json` |
| Formulaire et tableau de gestion GT | PASS | Aucun champ ni colonne de statut ; `verification_interface.json`, captures |
| Configuration et édition GT par API et formulaire | PASS | `test_configuration_gt.log`, création sans statut, lecture API sans statut, résumé d’édition sans ligne de statut |

Campagne principale : **82 tests réussis, 3 échecs, 1 test désélectionné** (`tests.log`). Campagne complémentaire : **33 tests réussis** (`tests_complementaires.log`). Le test de configuration a également été relancé après la correction du résumé d’édition : **1 réussi**. Ces nombres décrivent des campagnes distinctes et ne sont pas additionnés comme des cas uniques.

## Échecs annexes conservés dans la recette

La campagne élargie n’est pas intégralement verte :

- `test_report_permissions_and_ctc_entry_point` : le poste 19 ouvre `/ctc/rapports/`, mais le libellé « Créer un rapport » attendu par le test est absent.
- `test_expert_can_classify_existing_group` : le test transmet un ancien WG sans choisir le GT alors que le catalogue en contient ; le formulaire existant exige ce choix et répond 400 au lieu de 302.
- `test_president_browser_updates_reader_and_experts` : échec de session/lecteur dans le test avec serveur SQLite partagé ; relancé seul, le test atteint le lecteur mais son titre reste vide (`test_presidence_isole.log`).

Ces échecs ne sont pas masqués et aucune permission n’a été élargie pour les faire passer. Ils ne permettent pas de déclarer PASS l’ensemble de la plateforme. Les parcours de réception et les écrans GT directement concernés ont été exécutés séparément avec succès.

## Captures

Sur le serveur local réel `http://127.0.0.1:8001` : `reception_gt_desktop.png`, `reception_gt_mobile.png`, `formulaire_gt_desktop.png`, `edition_gt_desktop.png`, `edition_gt_mobile.png`, `gestion_gt_desktop.png`, `gestion_gt_mobile.png`.

Les captures du parcours complet, utilisant des dossiers et pièces de test sur copie isolée, sont dans `parcours_reception/`. Aucun dossier normatif réel n’a été créé pour cette modification.
