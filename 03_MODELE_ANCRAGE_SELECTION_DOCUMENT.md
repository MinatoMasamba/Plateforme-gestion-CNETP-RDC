# Modèle d’ancrage des sélections

Les champs historiques `version` et `clause_reference` sont conservés. Le champ JSON `anchor` mémorise une portée `SELECTION` ou `DOCUMENT`. Une sélection contient l’extrait exact, les positions de début/fin, l’index et la longueur de l’éditeur, l’identifiant de version, ainsi que les champs structurels/contextuels disponibles (`section_id`, `prefix`, `suffix`). La portée document entier n’invente pas de sélection.

Le serveur vérifie la forme et la cohérence avec la version de base ; les anciennes notes gardent un ancrage vide. Le client compare le passage exact aux positions mémorisées dans le rendu de la version liée. Il n’effectue aucun rapprochement approximatif. Si les positions, l’extrait ou la structure ne permettent pas de certifier la correspondance, il conserve l’extrait à gauche et indique que le passage n’a pas été localisé.

Les corrections postérieures au dépôt créent une ligne append-only `NormeTechnicalNoteRevision` avant la mise à jour autorisée du texte. Auteur, date, texte précédent, texte corrigé et motif sont conservés.
