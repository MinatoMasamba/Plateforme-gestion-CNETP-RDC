# Guide administrateur — Centre de communication CNE-ITP

Ce guide décrit l’utilisation quotidienne du centre de communication depuis la console d’administration.

## 1. Accès

1. Se connecter à la console CNE-ITP.
2. Ouvrir **Communications** dans le menu de gauche.
3. L’accès est réservé aux membres du groupe `Administrateurs CNE-ITP` et aux superutilisateurs.

Adresse type :

```text
https://<domaine>/dashboard/administration/communications/
```

## 2. Rôles et permissions

| Action | Permission |
|---|---|
| Consulter, créer, modifier un brouillon | `messaging.add_communicationcampaign` ou `messaging.change_communicationcampaign` |
| Approuver ou renvoyer | `messaging.approve_communicationcampaign` |
| Lancer un envoi collectif | `messaging.send_communicationcampaign` |
| Consulter et exporter les archives | `messaging.archive_communicationcampaign` |

Un auteur ne peut pas approuver sa propre communication, sauf superutilisateur. Le contrôle est effectué côté serveur.

## 3. Créer une communication

1. Cliquer sur **Nouvelle communication**.
2. Choisir le type :
   - Communiqué officiel numéroté ;
   - Note d’information ;
   - Convocation ;
   - Rappel ;
   - Message technique ;
   - Annonce de formation ;
   - Transmission de documents.
3. Renseigner le titre interne, l’objet envoyé et l’émetteur affiché.
4. Sélectionner éventuellement un modèle :
   - `COUR-01` : lettre ou note officielle ;
   - `GUIDE-01` : guide de formation ou de procédure ;
   - `RAP-01` : rapport d’activité et de performance.
5. Rédiger le corps HTML et, si possible, une version texte de secours.
6. Laisser **Approbation requise** activée pour les communications sensibles.
7. Enregistrer.

> Le numéro officiel n’est attribué qu’aux communications de type **Communiqué officiel**, au moment de l’approbation ou de l’envoi. Une note technique ne consomme jamais de numéro.

## 4. Ajouter des pièces jointes

1. Ouvrir l’onglet **Pièces jointes**.
2. Sélectionner un ou plusieurs fichiers.
3. Cliquer sur **Ajouter**.

Formats acceptés : PDF, DOC/DOCX, XLS/XLSX, PPT/PPTX, ODT/ODS, TXT/CSV, PNG/JPG.
Taille maximale : 10 Mo par fichier.
Les fichiers sont contrôlés (extension, signature, archive Office/ODF) et stockés dans un espace privé.

Les pièces jointes sont figées après le lancement de l’envoi.

## 5. Choisir les destinataires

1. Ouvrir **Destinataires**.
2. Cocher les critères souhaités :
   - tous les experts actifs ;
   - coordination du Secrétariat technique ;
   - une ou plusieurs sous-commissions ;
   - un ou plusieurs groupes de travail ;
   - des rôles institutionnels (ministre, CTC, COPIL, ST, administrateurs) ;
   - une sélection manuelle par identifiant ou adresse e-mail, une entrée par ligne.
3. Cliquer sur **Enregistrer et recalculer**.

Le rapport affiche :

- le nombre de destinataires retenus ;
- les exclusions avec leur motif ;
- les doublons évités ;
- les adresses absentes ou invalides ;
- la version d’organisation utilisée.

> Une adresse syntaxiquement valide n’est pas forcément une boîte existante. Le rapport le rappelle explicitement.

## 6. Prévisualiser et tester

### 6.1 Aperçu

Dans le détail de la communication, la section **Aperçu du message** affiche le rendu HTML. Le lien **Ouvrir dans un onglet** permet de vérifier le rendu dans un navigateur.

### 6.2 Envoi test

1. Saisir une adresse interne autorisée.
2. Cliquer sur **Envoyer un test**.

L’envoi test :

- ne crée aucun destinataire ;
- ne change pas le statut de la communication ;
- ajoute le préfixe `[TEST]` à l’objet ;
- n’est autorisé que vers une adresse configurée, l’adresse de l’administrateur connecté, ou en mode `DEBUG`.

## 7. Soumettre et approuver

1. Depuis le brouillon, cliquer sur **Soumettre à approbation**.
2. Le contenu est figé dans une version et les destinataires sont recalculés.
3. Un approbateur habilité ouvre la communication.
4. Il peut :
   - **Approuver** avec un commentaire ;
   - **Renvoyer en brouillon** avec un motif.

Après approbation, le contenu n’est plus modifiable. Toute modification ultérieure doit passer par une nouvelle communication ou une nouvelle version.

## 8. Envoyer collectivement

1. Vérifier le contenu, l’aperçu, les destinataires et le rapport d’exclusions.
2. Cocher **Je confirme l’envoi collectif après vérification du contenu et des destinataires.**
3. Cliquer sur **Lancer l’envoi collectif**.

Règles de sécurité :

- aucune adresse n’est placée en copie visible (`cc`/`bcc`) ;
- chaque destinataire reçoit un message individuel ;
- le statut « Envoyé » n’apparaît qu’après acceptation du fournisseur ;
- un échec partiel n’entraîne jamais le renvoi des destinataires déjà servis.

## 9. Suivre les résultats

Le détail affiche :

- retenus, envoyés, en attente, ignorés, échecs ;
- la liste nominative des destinataires et leur statut ;
- les tentatives d’envoi ;
- les exclusions et doublons ;
- les versions ;
- l’historique des actions.

### Relance

Si le statut est **Partiellement envoyé** ou **Échec**, le bouton **Relancer les échecs** remet uniquement les destinataires en échec dans la file. Les destinataires déjà envoyés ne sont pas contactés à nouveau.

## 10. Archives

1. Ouvrir **Archives**.
2. Rechercher par numéro, objet, titre, émetteur ou destinataire.
3. Filtrer par type et par date.
4. Consulter une archive pour voir :
   - le contenu réellement envoyé ;
   - les pièces jointes ;
   - les versions ;
   - les résultats de diffusion ;
   - l’historique.
5. Cliquer sur **Exporter le rapport CSV**.

L’archive conserve le contenu effectivement envoyé même si le brouillon a été modifié ensuite.

## 11. Bonnes pratiques

- Relire l’objet et le titre avant toute diffusion.
- Vérifier les exclusions et les doublons.
- Toujours envoyer un test avant une diffusion large.
- Utiliser l’approbation pour les communications sensibles.
- Ne pas joindre de fichier contenant des données personnelles non nécessaires.
- Ne pas utiliser le centre de communication pour des messages techniques internes sans lien institutionnel.
- Conserver les pièces jointes officielles dans l’archive.

## 12. Dépannage

| Problème | Cause probable | Solution |
|---|---|---|
| Accès refusé | compte hors groupe console | demander l’ajout au groupe `Administrateurs CNE-ITP` |
| Bouton d’envoi absent | permission d’envoi manquante ou statut non approuvé | vérifier les permissions et le statut |
| Auto-approbation refusée | auteur = approbateur | utiliser un autre compte habilité |
| Envoi test refusé | adresse non interne ou non autorisée | utiliser l’adresse de l’acteur ou configurer `COMMUNICATION_TEST_EMAILS` |
| Aucun destinataire | critères vides ou aucune affectation active | vérifier la version Phoenix et les affectations |
| Adresse invalide | adresse absente ou mal formée | corriger la fiche utilisateur |
| Fichier refusé | format, taille ou signature invalide | utiliser un format autorisé et un fichier valide |
| Statut bloqué en file | broker/Celery non disponible | exécuter la livraison ou vérifier le worker |
| Statut « Envoyé » absent | fournisseur non confirmé | consulter le suivi et les tentatives |
