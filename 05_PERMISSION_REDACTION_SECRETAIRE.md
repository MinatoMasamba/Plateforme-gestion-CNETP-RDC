# Permissions et rédaction

- Dépôt : `can_submit_note` calculé par `editorial_capabilities` (membre ou bureau désigné, note ouverte).
- Lecture : `can_read_notes` est exigé côté API à chaque chargement ; connaître un identifiant ou un lien profond ne confère aucun accès.
- Traitement : seul `can_review_notes`, réservé au secrétaire désigné, autorise les résolutions. La révision optimiste existante refuse les réponses obsolètes.
- Correction après dépôt : l’auteur actif peut corriger sa propre note ; le secrétaire habilité peut aussi corriger. Le texte et le motif sont archivés avant mise à jour. Les révisions historiques ne sont pas modifiables ni supprimables par le modèle.
- Rédaction : `can_write` reste réservé au secrétaire du GT pendant les phases de rédaction. Le serveur contrôle ce droit sur `create_version`; le rapporteur et le président ne reçoivent pas ce droit par leur fonction.
- La version créée référence explicitement la note de consolidation. L’API peut refuser une sauvegarde si la version de base a changé.

Les statuts de traitement restent ceux des résolutions existantes ; aucun statut privé BROUILLON ni état de validation normative n’est ajouté.
