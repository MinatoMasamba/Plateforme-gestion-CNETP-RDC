---
name: navigation-design
description: "Concevoir une navigation claire : barre latérale, barre supérieure, fils d'Ariane, onglets ou navigation basse. Utiliser pour un nouvel écran ou une refonte de parcours."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Conception de navigation

## Quand l'utiliser

Concevoir une navigation claire : barre latérale, barre supérieure, fils d'Ariane, onglets ou navigation basse. Utiliser pour un nouvel écran ou une refonte de parcours.

## Méthode

1. Cartographier les destinations et les rôles autorisés.
2. Limiter le nombre d'entrées principales et regrouper les fonctions secondaires.
3. Rendre l'emplacement courant visible.
4. Prévoir le retour, le fil d'Ariane et la navigation mobile.
5. Vérifier au clavier et avec un lecteur d'écran.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- L'utilisateur sait où il est et comment revenir.
- Les destinations interdites ne sont pas affichées.
- La navigation reste utilisable sur mobile.
- Le focus et les libellés sont accessibles.

## Références utiles

- `templates/`
- `templates/app/app.html`
- `flutter_app/`
