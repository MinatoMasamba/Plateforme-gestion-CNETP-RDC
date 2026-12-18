---
name: user-acceptance-testing
description: "Préparer et exécuter une recette fonctionnelle avec les métiers CNE-ITP. Utiliser avant une livraison ou une validation de circuit."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Recette métier

## Quand l'utiliser

Préparer et exécuter une recette fonctionnelle avec les métiers CNE-ITP. Utiliser avant une livraison ou une validation de circuit.

## Méthode

1. Lister les parcours et résultats attendus avec le métier.
2. Préparer des données réalistes et des comptes par rôle.
3. Exécuter les scénarios et noter les écarts.
4. Classer les anomalies par gravité et décider des suites.
5. Consigner la validation et les réserves.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Les parcours métier sont couverts.
- Les données et rôles sont réalistes.
- Les écarts sont classés.
- La décision de recette est tracée.

## Références utiles

- `seed_e2e`
- `tests/e2e/`
- `docs/`
