# Plan de complétion — six lots de réalisation

État de réalisation du 25 novembre : voir [ETAT_IMPLEMENTATION.md](ETAT_IMPLEMENTATION.md), avec les fonctions implémentées, les preuves de recette et les éléments qui restent à arbitrer. Ne pas lire les objectifs ci-dessous comme une certification globale.

Mise à jour du 25 novembre 2026 : ajout demandé du lot 6 consacré à l’interface de l’onglet Réunions. Ce document organise la réalisation à partir de l’audit ; il ne constitue pas une preuve de corrections déjà exécutées. Le registre technique détaillé reste [PLAN_CORRECTIONS.md](PLAN_CORRECTIONS.md).

| Lot | Résultat attendu | Condition de passage |
|---|---|---|
| 1 — Sécurité et permissions | Confidentialité des contributions, décisions et soumissions autorisées côté serveur | Cas autorisés et interdits testés, sans élargissement implicite des droits |
| 2 — Circuit normatif | Introduction, examens, refus, renvoi, reprise et transmission cohérents | Les refus et retours bloquent les sorties interdites ; un échec ne laisse pas une transition partielle |
| 3 — Parcours métier | Décisions accessibles, suivi financier réel et GED utilisable | Geste exécuté depuis l’écran du poste, résultat enregistré et relecture possible |
| 4 — Fonctions manquantes | Périmètre minimal défini puis raccordé aux services existants | Exigences et habilitations incertaines arbitrées avant leur implémentation |
| 5 — Recette complète | Scénarios institutionnels, permissions, reprise et interfaces vérifiés | Preuves conservées, limites explicites, aucun PASS global déduit d’un accueil ou d’une compilation |
| 6 — Interface de l’onglet Réunions | Création → invitation → détails → rejoindre la salle, puis retour et suivi | Parcours fonctionnel et visuellement vérifié avant/après sur desktop/mobile, clair/sombre |

La recette du lot 5 est répétée sur les parcours concernés après le lot 6. Le numéro de lot ne dispense jamais une correction de ses propres tests et contrôles visuels.

## Lot 6 — Réunions, de la création à rejoindre

### Parcours à compléter et vérifier

1. Ouvrir l’onglet Réunions dans les espaces qui le proposent, avec le bon périmètre de dossiers et de participants.
2. Créer une réunion depuis une interface accessible au profil habilité : objet, date/heure, mode, ordre du jour et participants selon les règles existantes. Afficher les erreurs de saisie au bon endroit et empêcher les créations involontaires en double.
3. Après création, retrouver immédiatement la réunion et ses détails. Pour une réunion pouvant commencer immédiatement, permettre de rejoindre depuis cette confirmation ou cette fiche, sans recherche supplémentaire. Pour une réunion planifiée, expliquer la disponibilité de la commande selon l’horaire et les droits ; ne pas contourner ces règles pour afficher un bouton actif.
4. Vérifier le parcours d’invitation jusqu’à la bonne réunion : réception dans le canal de test, ouverture du lien, authentification si nécessaire, retour au dossier et accès à la salle autorisée. Ne pas envoyer d’invitations réelles pendant la recette.
5. Rejoindre la salle et vérifier les états de chargement, autorisations micro/caméra, refus d’accès et indisponibilité du service. Un service vidéo indisponible doit être signalé explicitement ; un écran simulé n’est pas une preuve de connexion.
6. Quitter, fermer puis retrouver la réunion. Distinguer sortie du participant, fermeture de la salle et clôture métier de la réunion ; contrôler le statut enregistré et la possibilité de revenir selon les droits.

### Surfaces à examiner

- Onglets Réunions des espaces Expert, CTC/ST et Pilotage lorsqu’ils existent ; comparer les parcours sans supposer des droits identiques.
- Liste, fiche, formulaire de création, confirmation, invitation et salle : `templates/reunions/`, `web/meeting_room_views.py`, routes `meeting/`, `meetings/` de compatibilité et `app/salle/<id>/`.
- Contrats serveur dans `api/v1/meetings/` : création, périmètre et action rejoindre. Le raccordement réellement présent doit être vérifié avant toute réécriture.
- Flutter : vérifier séparément ce qui est branché et visualiser les écrans modifiés. Aucun résultat Django ne vaut automatiquement validation Flutter.

### Scénarios de réception

| Cas | Résultat à démontrer |
|---|---|
| Réunion immédiate, organisateur autorisé | Création enregistrée, fiche retrouvée et accès à la salle depuis le parcours de création |
| Réunion planifiée, participant invité | Date et état compréhensibles ; lien vers la bonne réunion ; accès selon les règles horaires et permissions |
| Champ manquant ou horaire invalide | Erreur lisible, données utiles conservées, aucune réunion créée à tort |
| Utilisateur non autorisé | Création ou accès refusé côté serveur ; aucune exposition d’une réunion hors périmètre |
| Service vidéo ou permission navigateur indisponible | Message exploitable et possibilité de revenir ; aucune fausse indication de connexion |
| Fermeture et retour | État métier préservé conformément à la règle ; aucune clôture automatique déduite de la seule fermeture de salle |

## Règle permanente : toujours visualiser

Pour **chaque changement d’interface**, et pas seulement le lot Réunions :

1. Ouvrir la version réellement servie, inspecter l’écran et conserver une capture avant correction.
2. Exécuter le geste professionnel concerné et identifier le défaut observé.
3. Corriger, puis rouvrir l’écran et refaire le même parcours.
4. Capturer et comparer après correction sur desktop et mobile, en clair et sombre.
5. Si le résultat n’est pas satisfaisant, reprendre la boucle. Passer au suivant seulement après vérification du résultat visuel **et** du résultat métier enregistré.

Les preuves de réalisation seront conservées dans un nouveau sous-dossier `06_PREUVES/COMPLETION/LOT_06_REUNIONS/` pour ce lot, avec captures avant/après et compte rendu des scénarios. Ce chemin est une destination prévue, pas une preuve déjà produite. Les essais doivent conserver une base, des fichiers et des identités fictives indépendants, avec notifications externes neutralisées.
