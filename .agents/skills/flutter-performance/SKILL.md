---
name: flutter-performance
description: "Diagnostiquer et corriger les lenteurs, reconstructions et surcharges d'un écran Flutter. Utiliser pour un défilement saccadé, un démarrage lent ou une consommation excessive."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Performance Flutter

## Quand l'utiliser

Diagnostiquer et corriger les lenteurs, reconstructions et surcharges d'un écran Flutter. Utiliser pour un défilement saccadé, un démarrage lent ou une consommation excessive.

## Méthode

1. Mesurer avant de modifier : temps de build, images par seconde, mémoire.
2. Repérer les reconstructions inutiles et les gros widgets.
3. Réduire les images, les animations et les appels réseau non nécessaires.
4. Utiliser le profiling Flutter et comparer avant/après.
5. Vérifier que la correction ne dégrade pas l'accessibilité.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- La mesure avant/après est documentée.
- Le défilement et les transitions restent fluides.
- Aucune fonctionnalité n'est supprimée sans accord.
- Les tests ciblés passent.

## Références utiles

- `flutter_app/`
- `flutter-fix-layout-issues`
