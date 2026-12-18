---
name: api-testing
description: "Tester un endpoint REST : contrat, permissions, erreurs et cas limites. Utiliser pour une nouvelle route ou une modification de sérialiseur."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests d'API

## Quand l'utiliser

Tester un endpoint REST : contrat, permissions, erreurs et cas limites. Utiliser pour une nouvelle route ou une modification de sérialiseur.

## Méthode

1. Lire le contrat et les permissions attendues.
2. Tester le chemin heureux avec des données valides.
3. Tester les champs manquants, invalides et les identifiants inconnus.
4. Tester les rôles autorisés et refusés.
5. Vérifier les codes HTTP et le format des erreurs.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Le contrat est couvert.
- Les permissions sont testées.
- Les cas limites sont couverts.
- Les tests sont isolés et rapides.

## Références utiles

- `tests/`
- `api/v1/`
- `pytest`
