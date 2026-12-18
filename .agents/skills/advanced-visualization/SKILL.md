---
name: advanced-visualization
description: "Concevoir des visualisations avancées (réseaux, cartes, chronologies, matrices) lorsque les graphiques standards ne suffisent pas. Utiliser pour D3.js ou une représentation sur mesure."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Visualisation avancée

## Quand l'utiliser

Concevoir des visualisations avancées (réseaux, cartes, chronologies, matrices) lorsque les graphiques standards ne suffisent pas. Utiliser pour D3.js ou une représentation sur mesure.

## Méthode

1. Justifier pourquoi un graphique standard ne suffit pas.
2. Réduire la dimension ou agréger les données avant de complexifier le rendu.
3. Prévoir une vue tabulaire équivalente et une légende explicite.
4. Isoler le code de rendu et tester les cas de données manquantes.
5. Mesurer le coût de rendu avant d'ajouter des animations.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- La visualisation reste compréhensible sans interaction.
- Les données manquantes et les valeurs extrêmes sont traitées.
- Une alternative accessible est disponible.
- Le rendu ne bloque pas l'écran sur les volumes réels.

## Références utiles

- `docs/design/prompts.md`
- `DESIGN.md`
