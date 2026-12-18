---
name: security-testing
description: "Vérifier les contrôles d'accès, les entrées et les fuites de données d'une fonctionnalité. Utiliser pour une nouvelle API, un formulaire ou un parcours sensible."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests de sécurité

## Quand l'utiliser

Vérifier les contrôles d'accès, les entrées et les fuites de données d'une fonctionnalité. Utiliser pour une nouvelle API, un formulaire ou un parcours sensible.

## Méthode

1. Identifier les actifs, rôles et actions sensibles.
2. Tester les accès non autorisés et les objets d'un autre utilisateur.
3. Vérifier les validations, la CSRF et les erreurs.
4. Chercher les fuites dans les réponses et les logs.
5. Consigner les constats avec leur gravité.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Les accès refusés sont testés.
- Les entrées invalides sont rejetées.
- Aucune donnée sensible n'est exposée.
- Les constats sont priorisés.

## Références utiles

- `django-security`
- `api/v1/`
- `tests/`
