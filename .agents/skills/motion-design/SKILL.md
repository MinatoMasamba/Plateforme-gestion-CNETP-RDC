---
name: motion-design
description: "Concevoir des animations utiles et sobres pour les interfaces CNE-ITP. Utiliser pour les transitions, les états, les chargements et les retours d'action."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Animation et mouvement

## Quand l'utiliser

Concevoir des animations utiles et sobres pour les interfaces CNE-ITP. Utiliser pour les transitions, les états, les chargements et les retours d'action.

## Méthode

1. Définir le rôle de l'animation : orienter, confirmer ou expliquer.
2. Préférer les transitions courtes et désactiver les effets décoratifs.
3. Respecter `prefers-reduced-motion`.
4. Ne pas animer les tableaux de données ni retarder une action.
5. Tester sur un appareil lent et vérifier les performances.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- L'animation ne bloque pas l'action.
- Le mouvement réduit est respecté.
- Les états sont compréhensibles sans animation.
- Le rendu reste fluide.

## Références utiles

- `DESIGN.md`
- `templates/static/css/institutional-ui.css`
