---
name: interactive-charts
description: "Créer des graphiques interactifs (survol, filtre, zoom, sélection) pour les écrans CNE-ITP. Utiliser pour Chart.js, ECharts ou un composant de graphique existant."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Graphiques interactifs

## Quand l'utiliser

Créer des graphiques interactifs (survol, filtre, zoom, sélection) pour les écrans CNE-ITP. Utiliser pour Chart.js, ECharts ou un composant de graphique existant.

## Méthode

1. Vérifier si un composant de graphique est déjà utilisé dans le projet.
2. Définir les interactions utiles et supprimer les animations décoratives.
3. Garder les contrôles accessibles au clavier et fournir une table de données.
4. Limiter le nombre de séries et de points envoyés au navigateur.
5. Tester le comportement sur mobile et avec des données volumineuses.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Les interactions ne bloquent pas la lecture des valeurs.
- Les filtres sont explicites et réversibles.
- Le composant reste utilisable sans survol (tactile et clavier).
- Les performances restent acceptables avec le volume réel.

## Références utiles

- `templates/app/app.html`
- `templates/static/js/components/`
