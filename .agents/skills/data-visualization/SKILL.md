---
name: data-visualization
description: "Concevoir des graphiques et tableaux de bord lisibles pour les données CNE-ITP. Utiliser pour choisir un type de graphique, structurer des séries, afficher des KPI ou corriger une visualisation trompeuse."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Visualisation de données

## Quand l'utiliser

Concevoir des graphiques et tableaux de bord lisibles pour les données CNE-ITP. Utiliser pour choisir un type de graphique, structurer des séries, afficher des KPI ou corriger une visualisation trompeuse.

## Méthode

1. Identifier la question métier et le public avant de choisir un graphique.
2. Préférer un graphique simple ; éviter les camemberts à nombreuses parts et les axes tronqués.
3. Afficher unités, période, source et état de chargement.
4. Prévoir une alternative textuelle ou tabulaire pour les données clés.
5. Vérifier les couleurs avec la palette institutionnelle et le contraste.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Le graphique répond à une question explicite.
- Les données, unités et périodes sont cohérentes.
- Le rendu reste lisible sur mobile et en mode sombre si prévu.
- Les états vide, chargement et erreur sont couverts.

## Références utiles

- `docs/design/prompts.md`
- `templates/static/css/institutional-ui.css`
