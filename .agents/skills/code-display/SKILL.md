---
name: code-display
description: "Afficher du code ou des extraits techniques avec Shiki, Prism ou un composant existant. Utiliser pour la documentation, les messages d'erreur ou les écrans d'audit."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Affichage de code

## Quand l'utiliser

Afficher du code ou des extraits techniques avec Shiki, Prism ou un composant existant. Utiliser pour la documentation, les messages d'erreur ou les écrans d'audit.

## Méthode

1. Vérifier le composant d'affichage déjà présent.
2. Préserver les espaces, l'indentation et la copie.
3. Prévoir une alternative en texte brut et un contraste suffisant.
4. Limiter la hauteur et permettre le défilement.
5. Éviter d'afficher des secrets ou des données personnelles.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Le code est lisible et copiable.
- Le défilement ne casse pas la mise en page.
- Aucun secret n'est affiché.
- Le rendu est vérifié sur mobile.

## Références utiles

- `templates/`
- `docs/`
