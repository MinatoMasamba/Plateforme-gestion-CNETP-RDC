---
name: visual-regression-testing
description: "Détecter les changements visuels involontaires d'une page ou d'un composant. Utiliser pour une refonte, une comparaison web/Flutter ou une revue UI."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests de régression visuelle

## Quand l'utiliser

Détecter les changements visuels involontaires d'une page ou d'un composant. Utiliser pour une refonte, une comparaison web/Flutter ou une revue UI.

## Méthode

1. Choisir des états et des tailles d'écran représentatifs.
2. Stabiliser les données, les polices et les animations.
3. Capturer une référence et comparer les images.
4. Analyser les différences et distinguer les changements voulus.
5. Mettre à jour la référence seulement après validation.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Les états et tailles sont documentés.
- Les captures sont reproductibles.
- Les différences sont expliquées.
- La référence est mise à jour consciemment.

## Références utiles

- `reports/`
- `scripts/`
- `cnetp-design`
