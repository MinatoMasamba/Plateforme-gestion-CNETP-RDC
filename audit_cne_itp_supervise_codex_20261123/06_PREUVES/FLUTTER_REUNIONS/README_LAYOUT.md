# Dimensions communes Flutter — vérification du 26 novembre 2026

Périmètre : `ExpertModule` et comparaison avec le widget réel `ExpertHistoryTab`. La sidebar est déjà commune à toutes les entrées (`_ExpertSidebarNavButton`, hauteur 42, texte 13) : aucune modification artificielle.

## Écart constaté avant correction

- Fenêtre 800 px avec rail 280 px, contenu 520 px : Historique marge 16, module marge 24.
- Fenêtre 600 px sans rail : Historique marge 24, module marge 16.
- Le module utilisait la largeur de fenêtre ; Historique utilise celle du contenu. Le titre du module était 22 contre le token commun 20.
- Le `DefaultTextStyle` du module ne reprenait pas la police du thème.

## Correction

Le module utilise maintenant `LayoutBuilder` : marge 16 sous 560 px disponibles, sinon 24 ; dégagement bas commun de 96 ; cartes étirées à la largeur disponible ; contenu occupant au moins la hauteur utile sans réduire la zone de défilement ; titre commun 20 et police héritée du thème. Les données, actions et droits sont inchangés.

## Preuves

Les huit images `before/` ont été produites et inspectées avant modification du fichier applicatif. Les huit images `after/` utilisent les mêmes fenêtres et widgets, en clair et sombre. Inspection personnelle : alignement des marges et largeurs, texte lisible, aucun débordement constaté.

Test : `flutter test --no-pub test/expert_module_layout_test.dart --timeout 60s` : 8 tests réussis, comparaison aux goldens sans régénération. Assertions complémentaires : largeur des cartes, padding disponible, titre 20, hauteur minimale et héritage Inter. L'adaptateur HTTP renvoie uniquement une liste vide fictive ; aucun compte ni donnée réels.

Limites : golden de widgets réels dans un shell de test, pas capture du navigateur de production. Le module représentatif contient une carte vide Réunions ; les interactions détaillées de Réunions sont vérifiées séparément. Les icônes Material apparaissent comme des carrés dans ce moteur de golden sans police d'icônes chargée ; aucune conclusion sur leurs glyphes en production. Les vérifications Chrome globales sont centralisées par le directeur.
