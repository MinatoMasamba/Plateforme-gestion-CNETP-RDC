---
name: flutter-charts
description: "Intégrer des graphiques dans l'application Flutter avec FL Chart ou le composant existant. Utiliser pour des KPI, séries temporelles ou tableaux de bord mobiles."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Graphiques Flutter

## Quand l'utiliser

Intégrer des graphiques dans l'application Flutter avec FL Chart ou le composant existant. Utiliser pour des KPI, séries temporelles ou tableaux de bord mobiles.

## Méthode

1. Vérifier les dépendances et composants graphiques déjà présents dans `flutter_app/`.
2. Choisir un graphique adapté à la taille mobile et à la question métier.
3. Gérer les états vide, chargement, erreur et données partielles.
4. Prévoir une alternative textuelle ou un tableau.
5. Tester sur petit écran et vérifier les performances.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Le graphique reste lisible sur un écran étroit.
- Les données et unités sont visibles.
- Les états dégradés sont couverts.
- `flutter analyze` et les tests ciblés passent.

## Références utiles

- `flutter_app/`
- `docs/PLAN_PARITE_EDITEUR_FLUTTER.md`
