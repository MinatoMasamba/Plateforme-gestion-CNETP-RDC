---
name: css-modern
description: "Utiliser Grid, Flexbox, container queries et variables CSS pour les interfaces CNE-ITP. Utiliser pour une mise en page, un composant responsive ou une correction de style."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# CSS moderne

## Quand l'utiliser

Utiliser Grid, Flexbox, container queries et variables CSS pour les interfaces CNE-ITP. Utiliser pour une mise en page, un composant responsive ou une correction de style.

## Méthode

1. Réutiliser les tokens et classes existants.
2. Choisir Grid pour les compositions bidimensionnelles, Flexbox pour les alignements.
3. Utiliser les container queries quand la largeur du composant compte.
4. Prévoir les petits écrans et les textes longs.
5. Vérifier le rendu réel et le contraste.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- La mise en page résiste aux contenus longs.
- Les breakpoints sont cohérents.
- Les tokens sont réutilisés.
- Le rendu est vérifié sur ordinateur et mobile.

## Références utiles

- `templates/static/css/`
- `DESIGN.md`
