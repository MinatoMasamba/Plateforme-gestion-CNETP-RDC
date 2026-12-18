---
name: flutter-figma-workflow
description: "Reproduire une maquette Figma dans Flutter sans perdre les tokens, les contraintes et les états. Utiliser pour une nouvelle maquette ou une comparaison de rendu."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Workflow Figma Flutter

## Quand l'utiliser

Reproduire une maquette Figma dans Flutter sans perdre les tokens, les contraintes et les états. Utiliser pour une nouvelle maquette ou une comparaison de rendu.

## Méthode

1. Lire les variables, contraintes, composants et variantes de la maquette.
2. Mapper les tokens Figma vers le thème Flutter existant.
3. Identifier ce que la maquette ne montre pas (états, responsive, données).
4. Construire avec les widgets existants et vérifier les écarts.
5. Comparer les captures au même état.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Les tokens et contraintes sont respectés.
- Les états absents de la maquette sont définis.
- Les écarts sont mesurés et justifiés.
- Le rendu réel est vérifié.

## Références utiles

- `flutter_app/`
- `docs/design/prompts.md`
- `cnetp-design`
