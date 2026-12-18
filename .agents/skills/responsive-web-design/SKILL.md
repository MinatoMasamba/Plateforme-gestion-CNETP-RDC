---
name: responsive-web-design
description: "Adapter une page ou un composant Django aux tailles d'écran et aux contenus variables. Utiliser pour corriger un débordement, une navigation ou une grille."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Responsive web

## Quand l'utiliser

Adapter une page ou un composant Django aux tailles d'écran et aux contenus variables. Utiliser pour corriger un débordement, une navigation ou une grille.

## Méthode

1. Tester aux largeurs réelles : mobile, tablette, ordinateur.
2. Identifier les points de rupture nécessaires, pas plus.
3. Prévoir les textes longs, les tableaux et les images.
4. Vérifier la navigation, le focus et le défilement.
5. Comparer les captures avant/après.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- Aucun débordement horizontal non voulu.
- Les actions restent accessibles sur mobile.
- Les tableaux et formulaires restent lisibles.
- Les captures sont vérifiées.

## Références utiles

- `templates/`
- `DESIGN.md`
