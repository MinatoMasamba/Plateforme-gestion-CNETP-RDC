---
name: iconography
description: "Choisir et intégrer des icônes Lucide de façon cohérente. Utiliser pour la navigation, les actions, les états et les messages."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Iconographie Lucide

## Quand l'utiliser

Choisir et intégrer des icônes Lucide de façon cohérente. Utiliser pour la navigation, les actions, les états et les messages.

## Méthode

1. Réutiliser les icônes déjà employées dans le projet.
2. Associer une icône à un libellé pour les actions ambiguës.
3. Garder une taille et une épaisseur de trait cohérentes.
4. Ne pas utiliser une icône seule pour une action destructrice.
5. Vérifier le contraste et l'alignement avec le texte.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Chaque icône a un rôle identifiable.
- Les actions critiques ont un libellé.
- Les icônes restent lisibles en petite taille.
- Le rendu est cohérent entre les écrans.

## Références utiles

- `templates/static/`
- `DESIGN.md`
