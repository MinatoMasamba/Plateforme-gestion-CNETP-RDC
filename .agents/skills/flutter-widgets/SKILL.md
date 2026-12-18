---
name: flutter-widgets
description: "Créer ou composer des widgets Flutter réutilisables pour l'application CNE-ITP. Utiliser pour extraire un composant, corriger un widget ou harmoniser un écran."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Widgets Flutter

## Quand l'utiliser

Créer ou composer des widgets Flutter réutilisables pour l'application CNE-ITP. Utiliser pour extraire un composant, corriger un widget ou harmoniser un écran.

## Méthode

1. Chercher un widget existant qui couvre déjà le besoin.
2. Garder une API petite et des paramètres explicites.
3. Séparer la présentation de la logique métier.
4. Prévoir les états et les tailles de contenu variables.
5. Ajouter un test de widget ciblé.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- Le widget est réutilisé ou justifié.
- Les états et tailles limites sont gérés.
- Le test de widget passe.
- Le rendu reste cohérent avec le thème.

## Références utiles

- `flutter_app/lib/`
- `cnetp-design`
