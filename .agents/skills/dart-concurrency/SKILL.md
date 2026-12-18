---
name: dart-concurrency
description: "Utiliser les isolate, les flux et l'asynchrone Dart sans bloquer l'interface. Utiliser pour un calcul lourd, un import massif ou un traitement en arrière-plan."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Concurrence Dart

## Quand l'utiliser

Utiliser les isolate, les flux et l'asynchrone Dart sans bloquer l'interface. Utiliser pour un calcul lourd, un import massif ou un traitement en arrière-plan.

## Méthode

1. Mesurer si le calcul bloque réellement l'interface.
2. Préférer l'asynchrone simple avant d'introduire un isolate.
3. Limiter les données copiées entre isolates.
4. Gérer l'annulation, les erreurs et la fin de vie.
5. Tester avec des volumes réalistes.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- L'interface reste réactive.
- Les erreurs et annulations sont gérées.
- Les données partagées sont minimisées.
- Les tests ciblés passent.

## Références utiles

- `flutter_app/`
- `dart-use-pattern-matching`
