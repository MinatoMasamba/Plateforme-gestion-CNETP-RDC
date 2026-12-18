---
name: component-architecture
description: "Structurer un composant réutilisable pour les interfaces Django ou Flutter. Utiliser pour extraire, fusionner ou stabiliser un composant."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Architecture de composants

## Quand l'utiliser

Structurer un composant réutilisable pour les interfaces Django ou Flutter. Utiliser pour extraire, fusionner ou stabiliser un composant.

## Méthode

1. Identifier les variantes et les contrats réellement utilisés.
2. Séparer la présentation, les données et les actions.
3. Définir les états et les tailles supportées.
4. Éviter les abstractions prématurées.
5. Ajouter ou mettre à jour les tests du composant.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- Le composant a une API claire.
- Les variantes sont justifiées.
- Les états sont couverts.
- Les tests passent.

## Références utiles

- `templates/static/js/components/`
- `flutter_app/lib/`
