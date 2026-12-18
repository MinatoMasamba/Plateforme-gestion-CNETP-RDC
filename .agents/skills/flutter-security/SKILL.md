---
name: flutter-security
description: "Sécuriser une fonctionnalité Flutter : stockage des jetons, appels API, données sensibles et permissions. Utiliser pour une nouvelle intégration ou une revue."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Sécurité Flutter

## Quand l'utiliser

Sécuriser une fonctionnalité Flutter : stockage des jetons, appels API, données sensibles et permissions. Utiliser pour une nouvelle intégration ou une revue.

## Méthode

1. Identifier les secrets, jetons et données personnelles manipulés.
2. Utiliser le stockage sécurisé prévu par la plateforme.
3. Vérifier les appels API, les certificats et les erreurs.
4. Ne pas journaliser les jetons ni les données sensibles.
5. Tester les cas de session expirée et d'accès refusé.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Aucun secret n'est codé en dur.
- Les jetons sont stockés de façon sécurisée.
- Les erreurs n'exposent pas de données sensibles.
- Les contrôles de rôle sont respectés.

## Références utiles

- `flutter_app/`
- `AGENTS.md`
