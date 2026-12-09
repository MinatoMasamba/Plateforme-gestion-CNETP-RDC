# UI/UX du poste 11 — Pôle 2

Poste : **Gestionnaire GED (documents, codification, versions)**. Pôle : **Documentation, codification et PTN**. Chef du pôle : poste 10.

## Changements d’interface

- Bandeau mobile compact : période, bouton d’actualisation et menu d’actions ; impression dans le menu, date de mise à jour sur une ligne secondaire.
- File documentaire : recherche déclenchable depuis son bouton et filtres d’état regroupés dans une section dépliable. Les filtres actifs restent indiqués et réinitialisables.
- Écrans étroits : toucher un dossier ouvre sa fiche directement ; titre sur toute la largeur et badge sur la ligne de référence ; bouton « Retour à la file des dossiers » et retour au haut du contenu.
- Écrans larges : file et fiche restent côte à côte pour comparer les dossiers.
- Commandes GED : hauteur minimale de 44 px et libellés adaptés à la largeur. Les sélecteurs de fichiers et de codes s’adaptent au formulaire mobile.
- Dossier déjà indexé : présentation de suivi des pièces, avec disparition des cases de préparation et du message invitant à indexer de nouveau.
- Actualisation : le contenu chargé reste visible avec une progression discrète ; la fiche n’est plus démontée pendant la requête.

## Validation

21 tests Flutter GED réussis, dont le parcours mobile file → fiche → retour, les tailles d’écran et les actions existantes. Analyse statique ciblée sans erreur.

Les captures de référence précédentes sont `boucle3_*`. Les captures UI suivantes utilisent `ux2_*` et `ux3_*`, sur la même copie isolée du poste 11. Les noms DEMO/SIM et les compteurs de cette copie ne constituent pas des statistiques institutionnelles.

Le lot porte sur la présentation et l’interaction Flutter. Les circuits serveur et les mandats réels ne sont pas modifiés.

## Lecture des comparaisons

- Référence initiale : `boucle3_*`, avant cette reprise UI/UX.
- Deuxième passage : `ux2_*` ; bandeau et navigation validés, puis constat du titre tronqué et du message de préparation sur un dossier indexé.
- Troisième passage : `ux3_*` ; contrôle des corrections issues de la revue visuelle.

Le dernier build utilise l’API habituelle sur 1111. Pour la recette, le navigateur redirige ses appels API vers le serveur réel de la copie isolée sur 1117. Les réponses ne sont pas remplacées par des valeurs statiques.
