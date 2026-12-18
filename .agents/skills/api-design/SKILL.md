---
name: api-design
description: "Concevoir un contrat d'API stable et cohérent pour le mobile et le web. Utiliser pour un nouvel endpoint, une version ou une correction de contrat."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Conception d'API

## Quand l'utiliser

Concevoir un contrat d'API stable et cohérent pour le mobile et le web. Utiliser pour un nouvel endpoint, une version ou une correction de contrat.

## Méthode

1. Définir la ressource, les champs et les erreurs.
2. Respecter les conventions de nommage et de pagination existantes.
3. Prévoir les permissions, les filtres et les cas vides.
4. Documenter les changements compatibles et incompatibles.
5. Tester le contrat avec des exemples réels.

## Règles CNE-ITP

- Placer la logique métier dans les services de `apps/<domain>/`, pas dans les vues.
- Utiliser les permissions et adhésions existantes ; ne pas contourner les contrôles de rôle.
- Après un changement de modèle, créer la migration dans l'app propriétaire et lancer `makemigrations --check --dry-run`.
- Ne pas dépendre de Redis, Celery, email, FCM, Twilio ou DeepSeek dans les tests.

## Vérification

- Le contrat est documenté.
- Les erreurs et permissions sont cohérentes.
- La compatibilité est évaluée.
- Les tests API passent.

## Références utiles

- `api/v1/`
- `api/v2/`
- `django-rest-framework`
