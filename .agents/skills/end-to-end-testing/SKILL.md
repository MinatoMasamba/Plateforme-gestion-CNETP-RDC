---
name: end-to-end-testing
description: "Écrire ou exécuter un test de parcours complet avec Playwright. Utiliser pour valider une action utilisateur de bout en bout."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests de bout en bout

## Quand l'utiliser

Écrire ou exécuter un test de parcours complet avec Playwright. Utiliser pour valider une action utilisateur de bout en bout.

## Méthode

1. Identifier le parcours critique et les rôles concernés.
2. Préparer les données avec le seed ou une fixture dédiée.
3. Écrire des sélecteurs stables et des attentes explicites.
4. Nettoyer les données et éviter les dépendances entre tests.
5. Conserver les captures et les traces en cas d'échec.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Le parcours critique est couvert.
- Les sélecteurs sont stables.
- Les données sont isolées.
- Les captures et traces sont conservées.

## Références utiles

- `tests/e2e/`
- `scripts/`
- `webapp-testing`
