---
name: data-table-design
description: "Concevoir des tableaux de données lisibles, triables et filtrables. Utiliser pour les listes métier, les dossiers, les pièces ou les utilisateurs."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Conception de tableaux de données

## Quand l'utiliser

Concevoir des tableaux de données lisibles, triables et filtrables. Utiliser pour les listes métier, les dossiers, les pièces ou les utilisateurs.

## Méthode

1. Définir les colonnes indispensables et masquer les informations secondaires.
2. Prévoir le tri, la recherche, la pagination et l'état sans résultat.
3. Aligner les nombres, formater les dates et les statuts de façon cohérente.
4. Rendre les actions de ligne explicites et accessibles au clavier.
5. Tester avec des libellés longs et un petit écran.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Les colonnes restent lisibles sans défilement horizontal excessif.
- Les actions sont accessibles et confirmées si destructrices.
- Les états vide, chargement et erreur sont visibles.
- Les droits par rôle sont respectés.

## Références utiles

- `templates/ctc/`
- `templates/pilotage/`
- `templates/app/app.html`
