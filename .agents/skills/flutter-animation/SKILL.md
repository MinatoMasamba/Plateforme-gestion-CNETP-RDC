---
name: flutter-animation
description: "Ajouter ou corriger une animation Flutter utile et sobre. Utiliser pour les transitions, les chargements, les confirmations et les états."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Animation Flutter

## Quand l'utiliser

Ajouter ou corriger une animation Flutter utile et sobre. Utiliser pour les transitions, les chargements, les confirmations et les états.

## Méthode

1. Définir le rôle de l'animation et sa durée.
2. Préférer les transitions intégrées et courtes.
3. Respecter les préférences d'accessibilité et le mouvement réduit.
4. Éviter les animations qui retardent une action.
5. Tester sur un appareil lent et vérifier les performances.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- L'animation ne bloque pas l'action.
- Le mouvement réduit est pris en charge.
- Les performances restent correctes.
- Le rendu est vérifié sur mobile.

## Références utiles

- `flutter_app/`
- `DESIGN.md`
