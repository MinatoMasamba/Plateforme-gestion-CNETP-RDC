---
name: dashboard-design
description: "Concevoir un tableau de bord CNE-ITP hiérarchisé : KPI, filtres, listes et actions. Utiliser pour le CTC, le Pilotage, l'expert ou un nouvel écran de synthèse."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Conception de tableaux de bord

## Quand l'utiliser

Concevoir un tableau de bord CNE-ITP hiérarchisé : KPI, filtres, listes et actions. Utiliser pour le CTC, le Pilotage, l'expert ou un nouvel écran de synthèse.

## Méthode

1. Identifier l'action principale et les trois informations les plus importantes.
2. Placer les filtres et la période près des données concernées.
3. Réduire le nombre de cartes et regrouper les indicateurs liés.
4. Prévoir les états vide, chargement, erreur et accès refusé.
5. Vérifier la densité et le défilement sur mobile.

## Règles CNE-ITP

- Lire `AGENTS.md`, `DESIGN.md` et la compétence `cnetp-design` avant de concevoir.
- Réutiliser les composants, tokens et motifs existants ; ne pas introduire de pile React.
- Palette officielle : `#0095c9`, `#fff24b`, `#db3832` ; tokens dans `templates/static/css/institutional-ui.css`.
- Vérifier le rendu réel sur ordinateur et mobile, y compris clavier, focus, états vides et erreurs.
- Signaler tout état non observé ou non couvert par la vérification.

## Vérification

- L'action principale est évidente au premier regard.
- Les KPI ont une source, une période et une unité.
- Les rôles ne voient que les données autorisées.
- Le rendu est vérifié sur ordinateur et mobile.

## Références utiles

- `templates/dashboard/`
- `apps/dashboard/`
- `templates/pilotage/`
