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
- `node --check` sur le module des notes et le rendu d’historique : réussi.
- Recette navigateur sur base SQLite temporaire : transmission immédiate, notification ciblée, ouverture directe, sélection et restauration après actualisation, traitement, édition secrétaire, création d’une nouvelle version liée, comparaison avec la précédente et consultation mobile ; résultat PASS (3 notes, 2 versions, 17 enregistrements d’archive de recette).
- `tests/test_editorial_workflow.py` : 13 tests passés, avec base de test isolée sous `/tmp/cnetp_test/`.
- Captures de recette : `reports/editorial_workflow/` (desktop secrétaire, vues mobile Notes/Norme, espace temporaire d’administration).

## Limites à consigner après recette

- Une ancienne note sans ancrage structuré n’est jamais surlignée ; sa clause et son extrait historique restent consultables.
- Le surlignage multi-bloc dépend de l’API CSS Custom Highlights du navigateur. Si elle est indisponible ou si les positions ne correspondent pas exactement, l’interface signale l’absence de localisation certaine.
- Aucun déploiement en production n’a été effectué.

La recette ne démontre pas la parité Flutter et n’a pas utilisé les données officielles. INEA reste exposé côté backend uniquement ; aucune interface INEA n’est ajoutée à `/app/`.
