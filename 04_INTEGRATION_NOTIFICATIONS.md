# Intégration des notifications

À la transmission réussie, la transaction crée la notification `TECHNICAL_NOTE` pour le seul secrétaire du groupe associé, si celui-ci est désigné. Elle contient l’identifiant de note, la norme, la version et le lien d’action. La création est protégée contre une nouvelle création pour la même note, puis la livraison existante est appelée après validation de la transaction.

Le lien vise `/app/?norme_id=…&tab=notes&note_id=…&version=…`. À l’ouverture, l’API de notes vérifie les droits ; l’écran sélectionne la note, affiche sa version et tente de placer le passage exact. Si l’utilisateur n’est pas habilité, l’API refuse la lecture.

Le centre de notifications reconnaît `TECHNICAL_NOTE` et ouvre cette cible. Aucune notification n’est créée pendant une saisie non transmise.
