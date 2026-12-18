---
name: accessibility-testing
description: "Vérifier l'accessibilité d'une page ou d'un parcours : clavier, contrastes, labels, structure et lecteur d'écran. Utiliser avant une livraison UI."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests d'accessibilité

## Quand l'utiliser

Vérifier l'accessibilité d'une page ou d'un parcours : clavier, contrastes, labels, structure et lecteur d'écran. Utiliser avant une livraison UI.

## Méthode

1. Tester la navigation au clavier et l'ordre de focus.
2. Vérifier les labels, les erreurs et les titres.
3. Contrôler les contrastes et les tailles de texte.
4. Tester avec un lecteur d'écran si disponible.
5. Consigner les problèmes et les corrections.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Le parcours est utilisable au clavier.
- Les formulaires sont étiquetés.
- Les contrastes sont suffisants.
- Les problèmes restants sont documentés.

## Références utiles

- `web-design-guidelines`
- `reports/`
- `tests/e2e/`
