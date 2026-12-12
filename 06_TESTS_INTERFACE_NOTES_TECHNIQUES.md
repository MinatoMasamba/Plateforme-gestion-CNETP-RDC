# Scénarios de test

Les essais d’écriture doivent utiliser la base de test ou la recette SQLite temporaire de `scripts/check_editorial_workflow_browser.py`.

- API : observation, recommandation, RAS et nouveaux types ; portée document entier et sélection ; justification/références ; ancrage mal formé ; version de base obsolète.
- Transmission : une notification par note au secrétaire ; aucune notification au rapporteur ; liens porteurs de norme, note et version.
- Confidentialité : membre autorisé, utilisateur sans affectation refusé, secrétaire limité à son mandat ; accès direct par URL soumis aux mêmes droits.
- Traçabilité : note déposée immuable par sauvegarde ordinaire ; correction append-only avec auteur, date, avant/après et motif ; résolution concurrente refusée.
- Interface : note choisie, version historique correspondante, plusieurs notes sur un même passage, passage multi-bloc, note document entier, passage introuvable sans faux surlignage.
- Rédaction : secrétaire autorisé, président/rapporteur refusés ; note rattachée à la nouvelle version ; version antérieure conservée et sauvegarde tardive refusée.
- Ergonomie : panneaux à défilement indépendant sur ordinateur, vues Notes/Norme sur téléphone, positions conservées et aucune largeur débordante.
- Non-régression : notes et résolutions existantes, API INEA backend (sans interface INEA dans cette livraison).
