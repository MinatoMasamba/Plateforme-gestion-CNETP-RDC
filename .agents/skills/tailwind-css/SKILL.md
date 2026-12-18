---
name: tailwind-css
description: "Utiliser Tailwind au runtime dans les templates CNE-ITP sans introduire de build Node. Utiliser pour styler une page ou un composant existant."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Tailwind CSS

## Quand l'utiliser

Utiliser Tailwind au runtime dans les templates CNE-ITP sans introduire de build Node. Utiliser pour styler une page ou un composant existant.

## Méthode

1. Vérifier la version et le mode de chargement déjà utilisés.
2. Réutiliser les tokens et classes du projet.
3. Éviter les valeurs arbitraires quand un token existe.
4. Ne pas ajouter d'étape de build Node.
5. Vérifier le rendu réel, y compris hors ligne si applicable.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- Les classes respectent la palette et les tokens.
- Aucun build Node n'est requis.
- Le rendu est cohérent avec les autres pages.
- Le responsive est vérifié.

## Références utiles

- `templates/static/vendor/tailwindcss.js`
- `templates/static/css/institutional-ui.css`
