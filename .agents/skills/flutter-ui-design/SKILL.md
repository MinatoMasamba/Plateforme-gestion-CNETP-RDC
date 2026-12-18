---
name: flutter-ui-design
description: "Concevoir ou corriger un écran Flutter CNE-ITP en respectant la hiérarchie, le thème et les états. Utiliser pour une nouvelle page, une refonte ou une comparaison avec le web."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Design d'interface Flutter

## Quand l'utiliser

Concevoir ou corriger un écran Flutter CNE-ITP en respectant la hiérarchie, le thème et les états. Utiliser pour une nouvelle page, une refonte ou une comparaison avec le web.

## Méthode

1. Lire `cnetp-design`, `DESIGN.md` et l'écran web correspondant si disponible.
2. Réutiliser les widgets, thèmes et espacements existants.
3. Définir le premier regard, l'action principale et les états.
4. Prévoir le responsive, le clavier et les erreurs.
5. Ouvrir le rendu réel et comparer les captures.

## Règles CNE-ITP

- Vérifier ce qui est réellement branché dans `flutter_app/` avant de supposer une parité web.
- Réutiliser les composants, thèmes et services existants ; respecter `cnetp-design`.
- Tester avec `flutter analyze` et les tests ciblés ; les tests API mockent Dio.
- Vérifier le rendu web et, si possible, natif ; signaler les écarts de parité.

## Vérification

- L'action principale est évidente.
- Le thème et les composants sont cohérents.
- Les états vide, chargement et erreur sont couverts.
- Le rendu web et natif est vérifié ou les écarts sont signalés.

## Références utiles

- `flutter_app/`
- `AUDIT_PARITE_UI_UX.md`
- `docs/PLAN_PARITE_EDITEUR_FLUTTER.md`
