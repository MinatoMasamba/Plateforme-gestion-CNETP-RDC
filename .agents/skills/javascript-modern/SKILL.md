---
name: javascript-modern
description: "Écrire ou corriger du JavaScript d'interface pour les pages Django et la SPA expert. Utiliser pour une interaction, un composant ou une correction de comportement."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# JavaScript moderne

## Quand l'utiliser

Écrire ou corriger du JavaScript d'interface pour les pages Django et la SPA expert. Utiliser pour une interaction, un composant ou une correction de comportement.

## Méthode

1. Chercher le code existant et son point d'initialisation.
2. Garder les fonctions petites et les effets de bord explicites.
3. Gérer les erreurs, les annulations et les états de chargement.
4. Éviter les dépendances supplémentaires si le navigateur suffit.
5. Tester le parcours réel et les erreurs console.

## Règles CNE-ITP

- Les vrais endpoints REST sont dans `api/v1/` ; ne pas ajouter de logique métier dans les stubs `apps/*/views.py`.
- Pas de build Node : Tailwind est chargé au runtime et `templates/static/` est la source partagée.
- Respecter les routes, rôles et contrôles d'accès existants.
- Vérifier avec les tests Django et, pour l'UI, le rendu réel.

## Vérification

- L'interaction fonctionne sans rechargement inutile.
- Les erreurs sont gérées et visibles.
- Aucune erreur console inattendue.
- Le code reste compatible avec les navigateurs ciblés.

## Références utiles

- `templates/static/js/`
- `templates/app/app.html`
