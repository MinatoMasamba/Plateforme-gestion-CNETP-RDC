# Architecture de l’interface secrétaire

- L’onglet `notes` de `/app/` est ajouté à la navigation existante et conserve son état dans les paramètres d’URL.
- À gauche : recherche, filtres de résolution, liste, détail, justification, références et traitement motivé. Le pied avec « Passer en édition » reste fixe.
- À droite : version liée à la note rendue avec le même rendu documentaire que `NormVersionHistory`. Les zones Notes et Norme ont leurs propres conteneurs de défilement.
- Sur petit écran, les panneaux deviennent deux vues sélectionnables ; une sélection de note ouvre directement la vue Norme, avec retour à la vue Notes.
- Le mode rédaction monte `CnetpRichText` dans le panneau documentaire. Une sauvegarde utilise `create_version`, rattache la note sélectionnée et transmet la version de base attendue. Les versions précédentes restent dans l’historique.
- Les opérations de notes utilisent les API de `/api/v1/norms/{id}/technical-notes/`, `/editorial-status/` et `/technical-notes/{note_id}/review/`.

INEA et ses API restent hors de cette interface.
