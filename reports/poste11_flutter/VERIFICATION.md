# Flutter CTC — Poste 11 : corrections et recette du 10 novembre 2026

## Corrections

- File d’indexation : suppression du plafond visuel de 14 dossiers et ajout du chargement des pages suivantes de l’API, avec total réel.
- Fiche : conservation du dossier ouvert directement même s’il est absent de la page de file affichée ; relecture de sa fiche après une action et prise en compte du changement de notification.
- Bibliothèque, codes et anomalies : affichage de tous les éléments reçus au lieu de limites silencieuses de 25, 20 ou 30 éléments.
- Tableau de bord : titre « Espace documentaire », sous-titre, légende SC compacte interactive et placement des cartes de réception/suite documentaire après le graphique.
- Libellés longs : noms SC limités à une ligne avec ellipse et accès conservé aux dossiers ; heures des journaux converties dans le fuseau local.
- Période personnalisée : sélection des dates, transmission `date_from` / `date_to`, conservation de la période précédente en cas d’échec du serveur.

## Données et droits

Les deux mandats historiques ST-V3-11 de la base locale sont terminés. Les captures utilisent donc `/tmp/post11_flutter.sqlite3`, copie isolée de la base locale, avec un mandat de recette réactivé uniquement dans cette copie et son ancienne date de fin retirée. Ces captures ne prouvent pas qu’un titulaire dispose actuellement de droits en production. Le jeu copié contient déjà des dossiers nommés DEMO/SIM ; leurs nombres ne doivent pas être présentés comme un bilan institutionnel.

Le script exige une base dans `/tmp`, lance ses serveurs locaux et identifie un compte dont le contexte résout explicitement ST-V3-11. Les captures lisent les API réelles de cette copie. Les droits réels ne sont pas activés par le script. La préparation initiale du mandat de recette a déclenché un signal de notification ; sa tentative SMTP a échoué lors de la résolution DNS. Le script final utilise le backend email local de test.

## Vérifications

- 29 tests Django GED, tableau de bord et rapports réussis : périmètres, pièces privées, préconditions de rapport/code, indexation, versions, confirmation documentaire et validation d’entrée distincte.
- 19 tests Flutter GED réussis dans la suite complète finale, dont pagination, affichage mobile, ouverture de dossier, indexation, dates personnalisées, libellés longs et démarrage en petite surface.
- Régressions supplémentaires : choix de dates personnalisées et transmission à l’API ; absence de débordement avec un nom SC long sur écran de 390 pixels, et démarrage avec une surface initiale de 1 × 1 pixel.
- Analyse statique ciblée des fichiers GED : aucune erreur.
- Build Web final de contrôle réussi, lié à l’API de recette sur 1117.

## Comparaison visuelle

Les fichiers `boucle1_*` conservent le constat initial : titre absent et légende trop longue dans Flutter. Les captures `boucle2_*` et `boucle3_*` montrent les corrections et la navigation dans les panneaux GED à 1440 et 390 pixels. Une capture de chargement ne constitue pas une validation : le script final attend explicitement le titre GED, et attend le chargement de la file Web.

La structure du tableau de bord et sa densité ont été rapprochées. Les interfaces conservent des différences : composants Material, présentation des filtres et de la fiche, aides textuelles, actions du bandeau général. Aucune identité pixel par pixel ni parité de toutes les fonctions CTC hors poste 11 n’est affirmée.

Une indexation a été effectuée depuis le navigateur Flutter sur `NCD-DEMO-048` dans la copie isolée : POST 201, une nouvelle indexation/version persistée, processus toujours à l’étape `RECEPTION`. La source était une pièce existante réutilisée comme fichier de recette, rattachée uniquement dans la copie. Le chef du pôle 2 a reçu sa notification interne ; l’email de test est resté dans le backend local.

La confirmation par le poste 10 et la validation d’entrée par la coordination sont couvertes par les tests serveur. Leur navigation complète dans le navigateur n’a pas été rejouée dans cette recette Flutter du poste 11.

Le build de travail a été reconstruit avec l’API habituelle sur `1111`. Le build isolé de captures est conservé dans `/tmp/post11_flutter_web` avec son API sur `1117`.

## Dernier passage validé

Les journaux `boucle3_errors_1440.json`, `boucle3_errors_390.json` et `indexation_errors_1440.json` sont vides. Les réponses GED observées sont HTTP 200 ; l’indexation du navigateur a répondu HTTP 201. Les captures du troisième passage remplacent les tentatives interrompues et les captures de chargement des passages antérieurs.
