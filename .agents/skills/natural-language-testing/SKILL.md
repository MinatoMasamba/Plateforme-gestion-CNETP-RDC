---
name: natural-language-testing
description: "Transformer un besoin métier en scénario de test lisible. Utiliser pour préparer une recette, un test Playwright ou une validation avec un métier."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests en langage naturel

## Quand l'utiliser

Transformer un besoin métier en scénario de test lisible. Utiliser pour préparer une recette, un test Playwright ou une validation avec un métier.

## Méthode

1. Écrire le scénario avec un rôle, un objectif et un résultat attendu.
2. Découper en étapes observables.
3. Utiliser les termes métier du projet.
4. Prévoir les données de test et les cas d'erreur.
5. Faire valider le scénario par le métier.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Le scénario est compréhensible sans code.
- Chaque étape a un résultat observable.
- Les données de test sont définies.
- Le scénario est validé.

## Références utiles

- `tests/`
- `scripts/`
- `webapp-testing`
