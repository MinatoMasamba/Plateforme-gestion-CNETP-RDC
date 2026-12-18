---
name: performance-testing
description: "Mesurer la charge et la rapidité d'une fonctionnalité ou d'une API. Utiliser avant une mise en production ou après une optimisation."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests de performance

## Quand l'utiliser

Mesurer la charge et la rapidité d'une fonctionnalité ou d'une API. Utiliser avant une mise en production ou après une optimisation.

## Méthode

1. Définir les scénarios, volumes et objectifs de latence.
2. Utiliser PostgreSQL pour les tests de concurrence.
3. Mesurer les temps de réponse, erreurs et ressources.
4. Comparer avant/après et identifier le goulot.
5. Conserver le rapport et les conditions du test.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Les scénarios et objectifs sont explicites.
- Les mesures sont reproductibles.
- Le goulot est identifié.
- Le rapport est conservé.

## Références utiles

- `tests/load/`
- `locust`
- `reports/`
