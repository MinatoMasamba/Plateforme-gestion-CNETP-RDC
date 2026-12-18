---
name: django-security
description: "Sécuriser une vue, un formulaire ou une API Django. Utiliser pour les permissions, la CSRF, les données sensibles et les accès par rôle."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Sécurité Django

## Quand l'utiliser

Sécuriser une vue, un formulaire ou une API Django. Utiliser pour les permissions, la CSRF, les données sensibles et les accès par rôle.

## Méthode

1. Identifier les rôles, objets et actions concernés.
2. Vérifier les permissions côté serveur, pas seulement dans l'interface.
3. Protéger les POST avec CSRF et valider les entrées.
4. Ne pas exposer de secrets ou de données personnelles dans les logs.
5. Tester les accès autorisés et refusés.

## Règles CNE-ITP

- Placer la logique métier dans les services de `apps/<domain>/`, pas dans les vues.
- Utiliser les permissions et adhésions existantes ; ne pas contourner les contrôles de rôle.
- Après un changement de modèle, créer la migration dans l'app propriétaire et lancer `makemigrations --check --dry-run`.
- Ne pas dépendre de Redis, Celery, email, FCM, Twilio ou DeepSeek dans les tests.

## Vérification

- Les contrôles sont côté serveur.
- La CSRF et les validations sont en place.
- Aucune donnée sensible n'est exposée.
- Les tests de rôle passent.

## Références utiles

- `apps/`
- `api/v1/`
- `AGENTS.md`
