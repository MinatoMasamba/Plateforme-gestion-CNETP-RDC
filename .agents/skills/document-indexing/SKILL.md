---
name: document-indexing
description: "Construire un index de chapitres, sections, annexes et références pour un document long. Utiliser pour retrouver rapidement une information ou préparer une analyse."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Indexation de documents

## Quand l'utiliser

Construire un index de chapitres, sections, annexes et références pour un document long. Utiliser pour retrouver rapidement une information ou préparer une analyse.

## Méthode

1. Extraire les titres et numéros de page avec la même méthode que le document.
2. Normaliser les libellés et conserver les variantes.
3. Associer chaque entrée à un chemin stable (fichier, page, section).
4. Vérifier les doublons et les sections manquantes.
5. Livrer l'index dans un format lisible et réutilisable.

## Règles CNE-ITP

- Travailler sur une copie ou un fichier de sortie explicite ; ne pas écraser la source sans demande.
- Conserver la structure, les styles, les en-têtes et les métadonnées du document.
- Vérifier le rendu final et les pages ou sections sensibles.
- Ne jamais placer de pièces Phoenix privées dans `media/` ; utiliser le stockage privé prévu.

## Vérification

- Chaque entrée pointe vers une localisation vérifiée.
- Les doublons et lacunes sont signalés.
- L'index couvre toutes les sections attendues.
- Le format est exploitable par un humain et un agent.

## Références utiles

- `pdf`
- `docx`
- `xlsx`
