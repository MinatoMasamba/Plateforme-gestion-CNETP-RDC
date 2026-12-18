---
name: ux-writing
description: "Rédiger les libellés, messages, boutons, erreurs et états vides d'une interface CNE-ITP. Utiliser pour améliorer la clarté d'un écran."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Rédaction d'interface

## Quand l'utiliser

Rédiger les libellés, messages, boutons, erreurs et états vides d'une interface CNE-ITP. Utiliser pour améliorer la clarté d'un écran.

## Méthode

1. Nommer l'action avec un verbe concret et le résultat attendu.
2. Écrire les messages d'erreur avec la cause et la prochaine étape.
3. Éviter le jargon technique dans les textes destinés aux utilisateurs.
4. Prévoir les états vide, chargement, succès et refus.
5. Vérifier la longueur sur mobile et la traduction éventuelle.

## Règles CNE-ITP

- Écrire en français clair et concis ; conserver les termes CTM, WG/GT, SC, CTC, Copil, Phoenix, NCD et JO.
- Distinguer les faits vérifiés, les hypothèses et les recommandations.
- Ne pas inventer de chiffres, de citations, de références ou de décisions.
- Relire avec `humanizer` si disponible, sans changer le sens ni les faits.

## Vérification

- Les boutons décrivent une action.
- Les erreurs sont actionnables.
- Les textes tiennent sur mobile.
- Le vocabulaire est cohérent avec le reste du produit.

## Références utiles

- `templates/`
- `flutter_app/`
- `DESIGN.md`
