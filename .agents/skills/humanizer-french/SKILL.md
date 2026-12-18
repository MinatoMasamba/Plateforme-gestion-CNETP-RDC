---
name: humanizer-french
description: "Réécrire un texte français généré par IA pour qu'il soit naturel, précis et institutionnel. Utiliser pour les messages, notices, réponses et documents CNE-ITP."
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Humanisation du français

## Quand l'utiliser

Réécrire un texte français généré par IA pour qu'il soit naturel, précis et institutionnel. Utiliser pour les messages, notices, réponses et documents CNE-ITP.

## Méthode

1. Identifier le public, le ton et la décision attendue.
2. Supprimer les formules creuses, les répétitions et les contrastes artificiels.
3. Conserver les termes métier et les faits exacts.
4. Rendre les phrases directes et vérifier la terminologie.
5. Relire à voix haute et comparer au style des documents existants.

## Règles CNE-ITP

- Écrire en français clair et concis ; conserver les termes CTM, WG/GT, SC, CTC, Copil, Phoenix, NCD et JO.
- Distinguer les faits vérifiés, les hypothèses et les recommandations.
- Ne pas inventer de chiffres, de citations, de références ou de décisions.
- Relire avec `humanizer` si disponible, sans changer le sens ni les faits.

## Vérification

- Le texte ne contient pas de tics d'IA.
- Les termes métier sont conservés.
- Aucun fait ou chiffre n'a été ajouté.
- Le ton correspond au rôle et au canal.

## Références utiles

- `AGENTS.md`
- `docs/design/prompts.md`
