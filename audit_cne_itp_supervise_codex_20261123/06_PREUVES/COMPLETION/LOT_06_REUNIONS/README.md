# Lot 6 — preuves de réunions

Les captures de ce lot sont conservées dans [APRES](../APRES/) et les versions antérieures dans [BASELINE](../BASELINE/), sans duplication des images.

- `reunions_creation_*` : formulaire CTC, salle de plateforme, début immédiat.
- `reunion_creee_*` : convocation après POST de création réussi, bouton de salle et organisateur invité.
- `reunion_invitation_preparee_*` / `reunion_invitation_enregistree_*` : invitation d’une personne autorisée puis deuxième participant retrouvé.
- `reunion_invite_acces_*` : ouverture par cet invité de sa convocation et de la bonne salle.
- `reunion_planifiee_attente_*` : pas de bouton de salle avant ouverture, heure expliquée.
- `reunion_salle_*` : message d’indisponibilité LiveKit et retour à la fiche ; commandes micro/caméra désactivées.

Chaque famille contient ordinateur/téléphone et clair/sombre. Les scénarios sont rejouables avec les scripts dans [SCRIPTS](../SCRIPTS/). Le test de transport vidéo réel n’a pas été effectué : ne pas déduire une connexion média du seul chargement de salle.

Défaut réellement observé puis corrigé : textes illisibles en sombre. La capture antérieure est dans [ECARTS_CORRIGES](../ECARTS_CORRIGES/), les convocations après correction dans APRES. Les manifestes enregistrent le contrôle de débordement horizontal.
