---
name: django-architecture
description: "Organiser une fonctionnalité Django dans les bonnes applications, services et couches. Utiliser pour ajouter un domaine, déplacer de la logique ou réduire le couplage."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Architecture Django

## Quand l'utiliser

Organiser une fonctionnalité Django dans les bonnes applications, services et couches. Utiliser pour ajouter un domaine, déplacer de la logique ou réduire le couplage.

## Méthode

1. Identifier l'application propriétaire et les dépendances existantes.
2. Placer les modèles et migrations dans l'app concernée.
3. Mettre la logique métier dans un service, pas dans la vue.
4. Éviter les imports circulaires et les dépendances inverses.
5. Vérifier les tests et les migrations.

## Règles CNE-ITP

- Placer la logique métier dans les services de `apps/<domain>/`, pas dans les vues.
- Utiliser les permissions et adhésions existantes ; ne pas contourner les contrôles de rôle.
- Après un changement de modèle, créer la migration dans l'app propriétaire et lancer `makemigrations --check --dry-run`.
- Ne pas dépendre de Redis, Celery, email, FCM, Twilio ou DeepSeek dans les tests.

## Vérification

- La logique est au bon niveau.
- Les migrations sont dans l'app propriétaire.
- Aucun import circulaire n'est introduit.
- Les tests passent.

## Références utiles

- `apps/`
- `config/`
- `AGENTS.md`
