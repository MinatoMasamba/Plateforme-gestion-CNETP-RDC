# SKILLS_ROUTING.md — Routage dynamique des compétences

## Objectif

Permettre à tout agent de découvrir, charger, **combiner librement** et exploiter les compétences pertinentes selon la mission, sans intervention manuelle de l'utilisateur, indépendamment du modèle IA.

## Principes

1. **Découverte automatique** : les 120 compétences sont exposées par leur `name` + `description`. Aucune mention manuelle n'est requise pour qu'elles soient disponibles.
2. **Chargement progressif** : le corps d'un `SKILL.md` n'est chargé qu'à l'activation.
3. **Liberté de combinaison** : un agent peut mobiliser simultanément plusieurs compétences complémentaires. Un chevauchement n'est pas un conflit.
4. **Résolution contextuelle** : en cas de contradiction, l'agent tranche selon le contexte réel (rôle, module, données, technologie), jamais selon une règle de précédence figée.
5. **Contexte d'abord** : lire `AGENTS.md`, `CONTEXT_CNE_ITP.md`, Graphify, `DESIGN.md` et le code source avant de choisir les compétences.
6. **Traçabilité** : indiquer les compétences mobilisées et vérifier le résultat avant de déclarer la mission terminée.

## Processus de sélection

1. Classer la mission (UI, backend, document, test, rédaction, debug, revue, architecture, Flutter…).
2. Identifier les compétences pertinentes (une ou plusieurs, sans plafond artificiel).
3. Charger les compétences nécessaires seulement.
4. Combiner les compétences complémentaires (ex. `dashboard-design` + `data-visualization` + `ui-ux-pro-max` + `iconography` pour un tableau de bord).
5. Résoudre les contradictions au cas par cas, à partir du contexte réel.
6. Vérifier le résultat (tests, rendu réel, captures) et consigner les compétences utilisées.

## Exemples de combinaison

| Mission | Compétences mobilisables (ensemble) |
|---|---|
| Tableau de bord administratif | `dashboard-design`, `data-visualization`, `interactive-charts`, `data-table-design`, `iconography`, `ui-ux-pro-max`, `impeccable`, `cnetp-design` |
| Interface Flutter professionnelle | `flutter-ui-design`, `flutter-widgets`, `flutter-apply-architecture-best-practices`, `flutter-build-responsive-layout`, `impeccable`, `cnetp-design` |
| Page HTML/CSS/Tailwind | `html-semantic`, `css-modern`, `tailwind-css`, `responsive-web-design`, `frontend-design`, `web-design-guidelines` |
| Rapport PDF structuré | `long-document-processing`, `document-indexing`, `document-verification`, `pdf`, `docx`, `pptx` |
| Campagne de tests | `natural-language-testing`, `end-to-end-testing`, `api-testing`, `role-permission-testing`, `performance-testing`, `webapp-testing` |
| Optimisation de code | `ponytail`, `systematic-debugging`, `database-optimization` |
| Analyse d'architecture | `graphify`, `context-management`, `django-architecture` |

## Règles anti-rigidité

- Ne pas imposer « une seule compétence par domaine ».
- Ne pas bloquer le chargement simultané de compétences couvrant le même sujet.
- Ne pas considérer un chevauchement comme un conflit par défaut.
- Toute règle de précédence est indicative, jamais mécanique.
