# Rapport d’implémentation — notes techniques

## Éléments réalisés

- Ajout des champs d’ancrage, justification et références à `NormeTechnicalNote`, avec les types `PROPOSITION_ADAPTATION` et `DEMANDE_CLARIFICATION` conservant les types antérieurs.
- Ajout d’un historique append-only pour les corrections de notes déjà transmises.
- Ajout du module responsive Notes techniques à `/app/`, du deep link vers une note, d’une transmission immédiate, des filtres, du détail et des traitements autorisés.
- Rendu de version partagé avec `NormVersionHistory`, édition avec `CnetpRichText`, enregistrement via `create_version` et liaison explicite de la note.
- Notification ciblée au secrétaire ; INEA reste backend seulement.

## Vérifications

- `manage.py check` : réussi.
- `makemigrations --check --dry-run` : aucune migration manquante après génération de la migration d’ancrage.
- Tests ciblés et recette navigateur : résultats à renseigner après exécution finale.

## Limites à consigner après recette

- Une ancienne note sans ancrage structuré n’est jamais surlignée ; sa clause et son extrait historique restent consultables.
- Le surlignage multi-bloc dépend de l’API CSS Custom Highlights du navigateur. Si elle est indisponible ou si les positions ne correspondent pas exactement, l’interface signale l’absence de localisation certaine.
- Aucun déploiement en production n’a été effectué.
