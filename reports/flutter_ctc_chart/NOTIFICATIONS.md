# Notifications Flutter CTC

Source : centre de notifications ST existant et partagé avec le HTML (`GET /api/v1/st/notifications/`, `POST /api/v1/st/notifications/read/`). Aucun nouveau modèle ni envoi externe.

- Cloche cliquable sur ordinateur et mobile, badge des non lues.
- Centre avec filtres Toutes / Non lues, détail complet et date.
- Lecture enregistrée côté serveur avant mise à jour du compteur; refus serveur conservé comme erreur sans faux décrément.
- Rafraîchissement à l’ouverture, manuel et toutes les 60 secondes; arrêt du minuteur à la fermeture de l’espace CTC.
- Lien vers la fiche exacte du dossier via l’API de détail, indépendamment de la pagination de la file.

Vérifications : 5 tests spécifiques notifications (dont UI 390 et 1280 px), 24 régressions CTC/GED et 1 test d’ouverture du dossier précis réussis; analyse Flutter sans erreur; `git diff --check` sans erreur.

Dans le navigateur : ouverture de la cloche, du détail réel NCD-DEMO-047 puis de la fiche NCD-DEMO-047. Le cas était déjà lu dans les données existantes; le total réel est 0 non lue. Le décrément et sa persistance sont vérifiés avec un serveur simulé dans les tests, sans créer de notification fictive dans la base locale.
