---
name: html-semantic
description: "Écrire un HTML sémantique, accessible et maintenable pour les pages Django. Utiliser pour une nouvelle page, un formulaire ou une correction d'accessibilité."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# HTML sémantique

## Quand l'utiliser

Écrire un HTML sémantique, accessible et maintenable pour les pages Django. Utiliser pour une nouvelle page, un formulaire ou une correction d'accessibilité.

## Méthode

1. Utiliser les éléments natifs adaptés (button, nav, main, table, label).
2. Conserver une hiérarchie de titres cohérente.
3. Associer les labels, aides et erreurs aux champs.
4. Éviter les div cliquables et les rôles ARIA inutiles.
5. Vérifier au clavier et avec un lecteur d'écran.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- La structure du document est logique.
- Les formulaires sont étiquetés.
- La navigation au clavier fonctionne.
- Les rôles ARIA sont justifiés.

## Références utiles

- `templates/`
- `web-design-guidelines`
