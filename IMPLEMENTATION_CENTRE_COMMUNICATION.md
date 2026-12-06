# Implémentation du Centre de communication CNE-ITP

**Branche :** `feature/centre-communication-admin-2026-12-06`
**Statut :** implémenté, testé en base de test, **non déployé en production**.

## 1. Vue d’ensemble

Le centre de communication est intégré à la console CNE-ITP sous `/dashboard/administration/communications/`. Il s’appuie sur l’application Django `apps.messaging` et réutilise le moteur d’envoi existant.

Fonctionnellement, il permet :

1. de créer une communication institutionnelle ;
2. de choisir un type et éventuellement un modèle documentaire ;
3. de rédiger un contenu HTML et une version texte ;
4. d’ajouter des pièces jointes contrôlées ;
5. de sélectionner des destinataires à partir des données actives ;
6. de vérifier les destinataires, exclusions, doublons et anomalies ;
7. de prévisualiser le rendu ;
8. d’envoyer un test vers une adresse interne autorisée ;
9. de soumettre à approbation ;
10. d’approuver ou de renvoyer en brouillon ;
11. de lancer un envoi collectif après confirmation explicite ;
12. de suivre les résultats et de relancer les seuls échecs ;
13. de consulter et exporter les archives.

## 2. Modèles ajoutés

Fichier : `apps/messaging/communication_models.py`, importé par `apps/messaging/models.py`.

### 2.1 `CommunicationTemplate`

Modèle documentaire réutilisable : `COUR-01`, `GUIDE-01`, `RAP-01`. Champs : code, nom, description, objet type, corps HTML, texte, actif, ordre.

### 2.2 `CommunicationCampaign`

Campagne de communication. Champs principaux :

- `reference` UUID publique, `kind`, `title`, `subject`, `sender_name` ;
- `body_html`, `body_text` ;
- `status`, `requires_approval`, `template` ;
- `official_communique` : lien vers `CommuniqueOfficiel` uniquement pour le type officiel ;
- `organisation_version` : version Phoenix utilisée pour les destinataires ;
- `audience` : critères de sélection ;
- `audience_report` : rapport de contrôle (retenus, exclus, avertissements) ;
- `test_email`, `test_sent_at` ;
- `submitted_at/by`, `approved_at/by`, `queued_at`, `sent_at/by` ;
- `sent_subject`, `sent_body_html`, `sent_body_text`, `sent_snapshot_at` ;
- `sent_version`, `sent_attachment_manifest` ;
- `last_error`.

Permissions personnalisées :

- `messaging.approve_communicationcampaign` ;
- `messaging.send_communicationcampaign` ;
- `messaging.archive_communicationcampaign`.

### 2.3 `CommunicationVersion`

Version figée du contenu. La version référencée par `campaign.sent_version` est **immuable** : sa modification et sa suppression sont refusées.

### 2.4 `CommunicationAttachment`

Pièce jointe privée : fichier, nom original, MIME, taille, SHA-256, auteur. Stockage via `DispatchPrivateStorage`, avec contrôle par `file_metadata` (taille 10 Mo, extensions autorisées, signature PDF/Office/image, archive Office/ODF).

### 2.5 `CommunicationRecipient`

Destinataire retenu avec instantané du nom, de l’adresse et de la source. Statuts : `PENDING`, `SENDING`, `SENT`, `FAILED`, `SKIPPED`, `EXCLUDED` (les exclusions sont principalement conservées dans `audience_report`).

### 2.6 `CommunicationDeliveryAttempt`

Historique de chaque tentative : numéro, résultat, erreur, dates. Contrainte d’unicité `(recipient, number)`.

### 2.7 `CommunicationEvent`

Journal immuable des actions : création, modification, soumission, approbation, rejet, test, file d’envoi, résultat de livraison, relance, exclusion, numéro officiel.

## 3. Services métier

Fichier : `apps/messaging/communication_services.py`.

### 3.1 Permissions

- `can_manage` : superutilisateur ou permission ajout/modification ;
- `can_approve` : permission d’approbation ;
- `can_send` : permission d’envoi collectif ;
- `can_archive` : permission d’archive ou gestion ;
- `require_*` : refus serveur explicite.

L’auteur ne peut pas approuver sa propre communication, sauf superutilisateur. Le contrôle est serveur, pas seulement visuel.

### 3.2 Résolution des destinataires

`resolve_audience(campaign)` construit un rapport à partir de :

- tous les experts actifs ;
- des SC sélectionnées, via `target_recipients` ;
- des GT sélectionnés, via `target_recipients` ;
- de la coordination ST (mandats actifs, `st_sub_role` renseigné) ;
- des rôles : ministre, CTC, COPIL, ST, administrateurs de la console ;
- d’une sélection manuelle par identifiant ou adresse.

Règles appliquées :

- version d’organisation courante ;
- SC/GT validés ou actifs ;
- mandats/affectations actifs à la date du jour ;
- comptes actifs ;
- validation syntaxique des adresses ;
- déduplication par adresse normalisée ;
- exclusions motivées et avertissements conservés dans `audience_report` ;
- aucune promesse d’existence réelle de la boîte.

`build_campaign_recipients` supprime puis recrée les destinataires d’un brouillon. Il refuse après lancement de l’envoi.

### 3.3 Cycle de vie

| Transition | Service | Contrôles |
|---|---|---|
| Création | formulaire console | permissions de gestion |
| Soumission | `submit_for_approval` | contenu, destinataires, version figée |
| Approbation | `approve` | permission, statut, auteur ≠ approbateur |
| Rejet | `reject` | permission, retour en brouillon |
| Envoi test | `send_test` | adresse interne autorisée, aucun destinataire créé |
| Envoi collectif | `send_campaign` | confirmation explicite, approbation si requise, snapshot |
| Livraison | `deliver_communication_emails` | file d’attente, un seul envoi par destinataire |
| Relance | `retry_failed` | seuls les destinataires `FAILED` |
| Archive | `archive_queryset` | permission d’archive |

### 3.4 Statuts

- `DRAFT` : Enregistré ;
- `PENDING_APPROVAL` : En attente d’approbation ;
- `APPROVED` : Approuvé ;
- `QUEUED` : En file d’envoi ;
- `SENDING` : En cours d’envoi ;
- `SENT` : Envoyé et accepté par le fournisseur ;
- `PARTIAL` : Partiellement envoyé ;
- `FAILED` : Échec ;
- `CANCELLED` : Annulé (prévu).

Le statut `SENT` n’est jamais posé avant le résultat du fournisseur.

### 3.5 Numérotation officielle

`ensure_official_number(campaign, actor)` crée un `CommuniqueOfficiel` **uniquement** pour le type `COMMUNIQUE_OFFICIEL`, au moment de l’approbation ou de l’envoi. Une note technique, une convocation ou un rappel ne consomme donc aucun numéro officiel.

Le PDF officiel existant reste stocké via `CommuniqueOfficiel.fichier_pdf` et n’est pas régénéré.

### 3.6 Envoi et sécurité

- `EmailMultiAlternatives` avec `to=[adresse_unique]` ;
- aucun `cc`, aucun `bcc`, aucune liste d’adresses dans les en-têtes ;
- pièces jointes relues depuis le stockage privé ;
- envoi test vers une adresse interne autorisée : `COMMUNICATION_TEST_EMAILS`, adresse de l’acteur, ou mode `DEBUG` ;
- envoi collectif interdit sans `confirm=True` ;
- reprise sans double envoi : un destinataire `SENT` n’est jamais retraité ;
- chaque tentative est historisée ;
- la version et le contenu réellement envoyés sont figés dans `sent_*`.

### 3.7 Archivage

`archive_queryset` filtre par recherche libre, type, date de début et date de fin. La recherche couvre le titre, l’objet, l’objet envoyé, l’émetteur, le numéro officiel, le nom et l’adresse des destinataires.

`export_archive_csv` produit un rapport avec référence, type, numéro, titre, objet envoyé, auteur, statut, dates et compteurs.

## 4. Interface console

### 4.1 Routes

Ajoutées dans `apps/dashboard/console_urls.py` :

| Route | Nom | Rôle |
|---|---|---|
| `/communications/` | `communications` | tableau de bord et liste |
| `/communications/nouvelle/` | `communication_create` | création |
| `/communications/<uuid>/` | `communication_detail` | suivi |
| `/communications/<uuid>/modifier/` | `communication_edit` | contenu |
| `/communications/<uuid>/destinataires/` | `communication_audience` | critères et contrôle |
| `/communications/<uuid>/pieces-jointes/` | `communication_attachments` | pièces jointes |
| `/communications/<uuid>/apercu/` | `communication_preview` | rendu e-mail |
| `/communications/<uuid>/test/` | `communication_test` | envoi test |
| `/communications/<uuid>/soumettre/` | `communication_submit` | soumission |
| `/communications/<uuid>/approuver/` | `communication_approve` | approbation |
| `/communications/<uuid>/rejeter/` | `communication_reject` | rejet |
| `/communications/<uuid>/envoyer/` | `communication_send` | envoi collectif |
| `/communications/<uuid>/relancer/` | `communication_retry` | relance des échecs |
| `/communications/archives/` | `communication_archive` | archives |
| `/communications/archives/export/` | `communication_archive_export` | export CSV |

### 4.2 Vues

Fichier : `apps/messaging/communication_views.py`.

Toutes les actions d’écriture sont en POST avec jeton CSRF. Les vues vérifient les permissions serveur. Les actions de test, envoi et relance sont refusées si l’utilisateur n’a pas la permission correspondante.

### 4.3 Formulaires

Fichier : `apps/messaging/communication_forms.py`.

- `CampaignForm` : type, titre, objet, émetteur, modèle, HTML, texte, approbation ;
- `AudienceForm` : experts, ST, SC, GT, rôles, sélection manuelle ;
- `TestSendForm`, `ApprovalForm`, `SendForm`, `ArchiveSearchForm` ;
- `AttachmentUploadForm` et upload multiple via `request.FILES.getlist`.

### 4.4 Templates

- `apps/messaging/templates/messaging/console/communication_home.html`
- `communication_form.html`
- `communication_audience.html`
- `communication_attachments.html`
- `communication_detail.html`
- `communication_archive.html`
- `apps/messaging/templates/messaging/emails/communication.html`

Le rendu e-mail utilise des tableaux et des styles inline compatibles avec les clients de messagerie. Le design system de la console est réutilisé (`console-card`, `console-metrics`, `console-table`, `console-btn`, `console-badge`, etc.).

Le lien « Communications » a été ajouté à la navigation de `dashboard/console/base.html`.

## 5. Commandes et intégration

Une commande de démonstration et d’exploitation a été ajoutée :

```bash
python manage.py envoyer_communication <reference> --user <username>
python manage.py envoyer_communication <reference> --test interne@cnetp.cd --deliver
python manage.py envoyer_communication <reference> --send --confirm ENVOYER-<reference> --deliver
python manage.py envoyer_communication <reference> --retry --deliver
```

Elle réutilise les mêmes services que l’interface. Les commandes existantes restent inchangées.

## 6. Migrations

- `apps/messaging/migrations/0010_communicationcampaign_communicationevent_and_more.py` : modèles et contraintes.
- `apps/messaging/migrations/0011_seed_communication_templates.py` : modèles `COUR-01`, `GUIDE-01`, `RAP-01`.

Aucune table existante n’a été supprimée ou renommée.

## 7. Configuration

Paramètre optionnel :

```python
COMMUNICATION_TEST_EMAILS = 'adresse1@cnetp.cd,adresse2@cnetp.cd'
```

Sans ce paramètre, l’envoi test reste limité à l’adresse de l’acteur connecté ou au mode `DEBUG`.

## 8. Limites connues

- Le rendu de l’aperçu est un rendu navigateur, pas une garantie de rendu identique dans tous les clients de messagerie.
- La validation syntaxique d’une adresse ne prouve pas l’existence de la boîte.
- Aucun webhook de statut fournisseur n’est intégré : le statut `SENT` signifie « accepté par le fournisseur SMTP », pas « lu ».
- L’envoi reste dépendant de la configuration SMTP de production.
- Les migrations complètes du dépôt peuvent être longues sur certaines bases ; les tests du centre utilisent `--no-migrations` pour cette raison.
- La sélection manuelle est limitée à un identifiant ou une adresse par ligne, sans recherche avancée paginée.
