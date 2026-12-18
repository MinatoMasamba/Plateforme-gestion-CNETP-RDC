---
name: design-tokens
description: "Définir et utiliser les tokens de couleur, d'espacement et de typographie CNE-ITP. Utiliser pour harmoniser un écran ou introduire une variante."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Design tokens

## Quand l'utiliser

Définir et utiliser les tokens de couleur, d'espacement et de typographie CNE-ITP. Utiliser pour harmoniser un écran ou introduire une variante.

## Méthode

1. Réutiliser les tokens existants dans `institutional-ui.css`.
2. Nommer les tokens par rôle, pas par valeur.
3. Éviter les couleurs codées en dur dans les composants.
4. Vérifier le contraste et les modes clair/sombre.
5. Documenter toute nouvelle variante.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- Les tokens sont réutilisés.
- Aucune couleur métier n'est codée en dur sans justification.
- Le contraste est suffisant.
- La documentation est à jour.

## Références utiles

- `templates/static/css/institutional-ui.css`
- `DESIGN.md`
