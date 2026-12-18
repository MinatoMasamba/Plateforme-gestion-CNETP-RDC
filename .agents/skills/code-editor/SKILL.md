---
name: code-editor
description: "Intégrer un éditeur de code (Monaco ou équivalent) pour un besoin d'édition réel. Utiliser uniquement si un simple champ texte ne suffit pas."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Éditeur de code

## Quand l'utiliser

Intégrer un éditeur de code (Monaco ou équivalent) pour un besoin d'édition réel. Utiliser uniquement si un simple champ texte ne suffit pas.

## Méthode

1. Justifier le besoin d'édition de code et les langages concernés.
2. Vérifier le poids, le chargement différé et la compatibilité mobile.
3. Configurer la validation, les raccourcis et l'accessibilité.
4. Prévoir une sauvegarde explicite et une gestion d'erreur.
5. Tester les performances et le comportement hors ligne.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- L'éditeur ne bloque pas le chargement de la page.
- Les erreurs de syntaxe sont visibles.
- Le contenu peut être sauvegardé et restauré.
- L'expérience mobile est acceptable ou explicitement dégradée.

## Références utiles

- `templates/`
- `docs/`
