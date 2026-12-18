---
name: database-optimization
description: "Diagnostiquer et corriger une requête lente ou un accès SQL inefficace. Utiliser pour les listes, les tableaux de bord et les relations complexes."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Optimisation base de données

## Quand l'utiliser

Diagnostiquer et corriger une requête lente ou un accès SQL inefficace. Utiliser pour les listes, les tableaux de bord et les relations complexes.

## Méthode

1. Mesurer la requête et identifier le volume réel.
2. Repérer les N+1 et utiliser les relations préchargées.
3. Ajouter un index seulement après analyse.
4. Vérifier les plans de requête et les migrations.
5. Tester avec un volume représentatif.

## Règles CNE-ITP

- Placer la logique métier dans les services de `apps/<domain>/`, pas dans les vues.
- Utiliser les permissions et adhésions existantes ; ne pas contourner les contrôles de rôle.
- Après un changement de modèle, créer la migration dans l'app propriétaire et lancer `makemigrations --check --dry-run`.
- Ne pas dépendre de Redis, Celery, email, FCM, Twilio ou DeepSeek dans les tests.

## Vérification

- La mesure avant/après est documentée.
- Les N+1 sont corrigés.
- Les index sont justifiés.
- Les migrations sont cohérentes.

## Références utiles

- `apps/`
- `api/v1/`
- `config/settings.py`
