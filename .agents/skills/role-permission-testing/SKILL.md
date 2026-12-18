---
name: role-permission-testing
description: "Vérifier que chaque rôle voit et fait uniquement ce qui est autorisé. Utiliser pour une page, une API ou un parcours métier."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tests des rôles et permissions

## Quand l'utiliser

Vérifier que chaque rôle voit et fait uniquement ce qui est autorisé. Utiliser pour une page, une API ou un parcours métier.

## Méthode

1. Lister les rôles et leurs permissions attendues.
2. Tester l'accès autorisé et refusé pour chaque rôle.
3. Vérifier les objets d'un autre utilisateur ou d'une autre organisation.
4. Tester les transitions de statut et les actions sensibles.
5. Consigner les écarts entre web et mobile.

## Règles CNE-ITP

- Utiliser pytest, pas `manage.py test`.
- Isoler les données ; ne pas dépendre de services externes.
- Tester les rôles et les cas d'erreur, pas seulement le chemin heureux.
- Pour l'UI, utiliser Playwright et conserver les captures dans `reports/`.

## Vérification

- Chaque rôle est couvert.
- Les accès interdits renvoient le bon code.
- Les objets hors périmètre sont inaccessibles.
- Les écarts web/mobile sont signalés.

## Références utiles

- `tests/`
- `seed_e2e`
- `AGENTS.md`
