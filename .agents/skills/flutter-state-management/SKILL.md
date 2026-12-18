---
name: flutter-state-management
description: "Choisir et structurer la gestion d'état d'un écran Flutter. Utiliser pour éviter les reconstructions inutiles, les états incohérents ou les dépendances circulaires."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Gestion d'état Flutter

## Quand l'utiliser

Choisir et structurer la gestion d'état d'un écran Flutter. Utiliser pour éviter les reconstructions inutiles, les états incohérents ou les dépendances circulaires.

## Méthode

1. Identifier les états locaux, partagés et persistants.
2. Réutiliser la solution déjà présente dans `flutter_app/`.
3. Séparer les états de chargement, succès, vide et erreur.
4. Éviter les singletons implicites et les effets de bord dans le build.
5. Tester les transitions d'état et la restauration.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Les états sont explicites et testables.
- Les reconstructions inutiles sont limitées.
- La solution respecte l'architecture existante.
- Les tests ciblés passent.

## Références utiles

- `flutter_app/`
- `flutter-apply-architecture-best-practices`
