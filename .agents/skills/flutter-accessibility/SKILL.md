---
name: flutter-accessibility
description: "Rendre un écran Flutter accessible au clavier, au lecteur d'écran et aux tailles de texte. Utiliser pour une revue ou une correction d'accessibilité."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Accessibilité Flutter

## Quand l'utiliser

Rendre un écran Flutter accessible au clavier, au lecteur d'écran et aux tailles de texte. Utiliser pour une revue ou une correction d'accessibilité.

## Méthode

1. Vérifier les libellés sémantiques et l'ordre de lecture.
2. Tester les tailles de texte et le contraste.
3. Rendre les actions accessibles au clavier et au tactile.
4. Éviter les informations portées uniquement par la couleur.
5. Tester avec un lecteur d'écran si disponible.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Les éléments interactifs ont un libellé.
- Le contraste et les tailles de texte sont suffisants.
- L'ordre de lecture est logique.
- Les états sont compréhensibles sans couleur.

## Références utiles

- `flutter_app/`
- `web-design-guidelines`
