---
name: django-rest-framework
description: "Concevoir ou corriger un endpoint DRF dans `api/v1/`. Utiliser pour un sérialiseur, une vue, une permission ou une pagination."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Django REST Framework

## Quand l'utiliser

Concevoir ou corriger un endpoint DRF dans `api/v1/`. Utiliser pour un sérialiseur, une vue, une permission ou une pagination.

## Méthode

1. Vérifier le routeur et les conventions de l'API existante.
2. Définir le sérialiseur, les champs et les validations.
3. Appliquer les permissions et les filtres par rôle.
4. Gérer les erreurs et les codes HTTP de façon cohérente.
5. Tester les cas autorisés et refusés.

## Règles CNE-ITP

- Placer la logique métier dans les services de `apps/<domain>/`, pas dans les vues.
- Utiliser les permissions et adhésions existantes ; ne pas contourner les contrôles de rôle.
- Après un changement de modèle, créer la migration dans l'app propriétaire et lancer `makemigrations --check --dry-run`.
- Ne pas dépendre de Redis, Celery, email, FCM, Twilio ou DeepSeek dans les tests.

## Vérification

- Le contrat de l'endpoint est explicite.
- Les permissions sont appliquées.
- Les erreurs sont cohérentes.
- Les tests API passent.

## Références utiles

- `api/v1/`
- `api/v1/urls.py`
- `django-security`
