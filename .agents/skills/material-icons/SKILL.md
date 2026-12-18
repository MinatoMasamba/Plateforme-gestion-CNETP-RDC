---
name: material-icons
description: "Utiliser Material Symbols dans les surfaces Flutter ou Material. Utiliser pour les icônes système, la navigation mobile et les états."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Icônes Material Symbols

## Quand l'utiliser

Utiliser Material Symbols dans les surfaces Flutter ou Material. Utiliser pour les icônes système, la navigation mobile et les états.

## Méthode

1. Préférer les icônes Material déjà disponibles dans Flutter.
2. Associer un libellé ou une infobulle aux icônes peu évidentes.
3. Respecter les tailles et les couleurs du thème.
4. Éviter de mélanger plusieurs familles d'icônes dans un même écran.
5. Vérifier le rendu sur mobile et en mode sombre.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Les icônes sont cohérentes avec le thème.
- Les actions critiques restent explicites.
- Le contraste est suffisant.
- Le rendu Flutter est vérifié.

## Références utiles

- `flutter_app/`
- `DESIGN.md`
