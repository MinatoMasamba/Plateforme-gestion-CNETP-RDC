---
name: diagram-design
description: "Créer des diagrammes de flux, de séquence ou d'architecture avec Mermaid. Utiliser pour documenter un circuit, un parcours ou une intégration."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Diagrammes Mermaid

## Quand l'utiliser

Créer des diagrammes de flux, de séquence ou d'architecture avec Mermaid. Utiliser pour documenter un circuit, un parcours ou une intégration.

## Méthode

1. Définir le message principal du diagramme et supprimer les détails inutiles.
2. Utiliser des libellés métier français et des nœuds courts.
3. Prévoir une légende et une version textuelle.
4. Vérifier le rendu sur fond clair et sombre.
5. Éviter les diagrammes trop larges sur mobile.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- Le diagramme se lit sans zoom excessif.
- Les libellés sont en français et cohérents.
- Une alternative textuelle est disponible.
- Le rendu est vérifié.

## Références utiles

- `docs/`
- `AGENTS.md`
