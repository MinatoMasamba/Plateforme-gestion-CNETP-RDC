---
name: django-templates
description: "Intégrer une page HTML dans les templates Django partagés. Utiliser pour une nouvelle page, un formulaire ou une correction de rendu."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Templates Django

## Quand l'utiliser

Intégrer une page HTML dans les templates Django partagés. Utiliser pour une nouvelle page, un formulaire ou une correction de rendu.

## Méthode

1. Identifier le template de base et les blocs disponibles.
2. Réutiliser les includes et composants existants.
3. Passer un contexte minimal et explicite.
4. Éviter la logique métier dans le template.
5. Vérifier le rendu réel et les permissions.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- Le template étend la base correcte.
- Le contexte est minimal.
- Les permissions sont vérifiées côté serveur.
- Le rendu est cohérent.

## Références utiles

- `templates/`
- `web/`
- `config/urls.py`
