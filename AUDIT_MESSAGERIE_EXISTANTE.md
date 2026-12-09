# Audit de la messagerie existante — CNE-ITP

**Date :** 6 décembre 2026
**Périmètre :** dépôt `Plateforme-gestion-CNETP-RDC`, branche de travail `feature/centre-communication-admin-2026-12-06`
**Objectif :** établir ce qui existait avant la création du centre de communication, ce qui pouvait être réutilisé et ce qui manquait pour piloter une communication institutionnelle depuis l’administration.

## 1. Contexte vérifié

- Le dépôt local contient la dernière version officielle disponible sur la branche `feature/consolidation-post-atelier-2026-11-30`.
- Le serveur `https://workalldomain.pythonanywhere.com` répond en HTTP 200.
- `https://workalldomain.pythonanywhere.com/admin/` redirige vers `/admin/login/?next=/admin/` : l’administration Django est accessible après authentification, mais aucun identifiant n’a été utilisé.
- Aucun envoi réel, aucune diffusion collective et aucun déploiement n’ont été effectués pendant l’audit.

## 2. Ce qui existait déjà

### 2.1 Modèles de messagerie

| Élément | Fichier | Constat |
|---|---|---|
| `Message` | `apps/messaging/models.py` | Messagerie de chat, liée aux réunions ou à un destinataire. |
| `CommuniqueEnvoi` | `apps/messaging/models.py` | Suivi nominatif d’envois de communiqués (HTML, texte, PDF). |
| `CommuniqueSequence` | `apps/messaging/models.py` | Compteur unique des numéros de communiqués officiels. |
| `CommuniqueOfficiel` | `apps/messaging/models.py` | Communiqué officiel numéroté automatiquement à la création, avec PDF original. |
| `InstitutionalDispatch` | `apps/messaging/dispatch_models.py` | Envoi institutionnel vers une SC ou un GT, avec pièce jointe privée. |
| `DispatchRecipient` | `apps/messaging/dispatch_models.py` | Destinataire figé, statut e-mail, accusé de lecture interne. |
| `DispatchEmailAttempt` | `apps/messaging/dispatch_models.py` | Historique des tentatives e-mail. |

### 2.2 Moteur d’envoi existant

`apps/messaging/dispatch_services.py` fournit déjà :

- `sender_mandate(user)` : contrôle du mandat ST confirmé ;
- `validated_target(sc_id, gt_id)` : une seule SC ou un seul GT, validé dans la version courante ;
- `target_recipients(sc, gt)` : destinataires réels à partir des affectations et mandats actifs ;
- `send_dispatch(...)` : création, déduplication par `request_key`, notification interne et fichier privé ;
- `retry_dispatch_emails(...)` : relance des seuls échecs ;
- `file_metadata(upload)` : taille, MIME, empreinte SHA-256, contrôle de signature ;
- `DispatchPrivateStorage` : stockage privé hors média public.

`apps/messaging/dispatch_delivery.py` exécute la livraison e-mail et `apps/messaging/tasks.py` l’expose via Celery.

`apps/messaging/official_dispatch.py` gère l’asset officiel du communiqué 003, les utilisateurs SC confirmés et l’archivage du communiqué officiel.

### 2.3 Administration et API

- `apps/messaging/admin.py` :
  - `CommuniqueOfficielAdmin` permet de créer/modifier un brouillon et d’attacher un PDF, mais **ne permet pas d’envoyer** ;
  - `CommuniqueEnvoiAdmin` est en lecture seule ;
  - `DispatchReadOnlyAdmin` interdit ajout, modification et suppression pour `InstitutionalDispatch`, `DispatchRecipient` et `DispatchEmailAttempt`.
- API : `api/v1/urls.py` expose `communications` via `InstitutionalDispatchViewSet` (`POST /api/v1/communications/`).
- `apps/ia_agent/services/neuronne_admin.py` utilise `send_dispatch` pour les messages SC/GT de l’assistant Neuronne.

### 2.4 Commandes existantes

- `apps/messaging/management/commands/diffuser_communique_003.py`
- `apps/messaging/management/commands/envoyer_communique_organisation.py`
- `apps/experts/management/commands/notifier_communique_profil.py`
- `apps/core/management/commands/notifier_mise_a_jour_profil.py`

Ces commandes prouvent que l’envoi existait, mais restait technique, dispersé et non pilotable depuis une interface.

### 2.5 Console d’administration

- `config/urls.py` monte `/admin/` (Django) et `/dashboard/administration/` (console CNE-ITP).
- `apps/dashboard/console_urls.py` ne contenait **aucune route de communication**.
- `apps/dashboard/console_registry.py` fournit un CRUD générique, sans actions métier ni inlines.
- `apps/dashboard/console_permissions.py` définit `has_console_access`, `console_required` et le groupe `Administrateurs CNE-ITP`.
- Le design system est dans `templates/static/css/console-admin.css` et `apps/dashboard/templates/dashboard/console/base.html`.

### 2.6 Gouvernance et destinataires

- `apps/governance/phoenix_models.py` : `OrganisationVersion`, `Organe` (COPIL, ST, ST_POLE, SC), `PosteOrganisation`, `GroupeCible`, `AffectationSousCommission`, `MandatOrganisation`.
- `apps/governance/phoenix_runtime.py` : `current_organisation_version()`, `current_st_version()`, `st_posts()`, `active_st_mandate()`.
- `apps/governance/st_operations.py` : `actor_mandate`, `writable`, verrou plateforme.
- Règle importante : ne pas mélanger LEGACY, ST v3 et Phoenix. Les destinataires doivent être recalculés depuis la version active et les mandats/affectations en cours.

### 2.7 Référentiel documentaire

`cne_itp_agent/REFERENTIEL_STRUCTURATION_DOCUMENTS.md` décrit notamment :

- `COUR-01` : lettre et note officielle, sans page de couverture ;
- `GUIDE-01` : guide de formation ou de procédure ;
- `RAP-01` : rapport d’activité et de performance.

La charte et les gabarits existent déjà dans `cne_itp_agent/src/` ; il ne faut pas les redéfinir.

## 3. Ce qui manquait

1. Un espace « Communications officielles » dans la console.
2. Un éditeur de contenu HTML institutionnel avec aperçu desktop/mobile.
3. Une sélection de destinataires par critères réels (experts, SC, GT, ST, rôles, manuel).
4. Un contrôle des adresses : syntaxe, absence, doublons, multi-affiliation, exclusions motivées.
5. Un circuit brouillon → soumission → approbation → envoi.
6. Un envoi test vers une adresse interne autorisée.
7. Un envoi collectif après confirmation explicite, sans adresses en copie visible.
8. Un suivi fin : retenus, envoyés, en attente, ignorés, échecs, tentatives.
9. Une relance des seuls échecs, sans double envoi.
10. Une archive avec contenu réellement envoyé, versions, pièces jointes, résultats et export.
11. Des permissions serveur distinctes pour consulter, approuver, envoyer et archiver.
12. Des tests couvrant les cas critiques.

## 4. Risques constatés avant implémentation

- **Envoi uniquement technique** : risque d’erreur manuelle et de perte de traçabilité.
- **Numérotation** : `CommuniqueOfficiel.save()` consomme un numéro dès la création d’un brouillon.
- **Destinataires** : le moteur existant cible une seule SC ou un seul GT ; il ne couvre pas une campagne multi-cibles.
- **Adresses** : `validate_email` ne prouve pas l’existence de la boîte ; le risque de faux positifs doit être affiché.
- **Doublons** : une même personne peut avoir plusieurs affectations ; la déduplication doit être explicite.
- **Confidentialité** : la liste nominative ne doit pas être visible par tous les destinataires.
- **Reprise** : un échec SMTP partiel ne doit jamais entraîner le renvoi des destinataires déjà servis.
- **Version envoyée** : une modification après envoi ne doit pas écraser le contenu réellement diffusé.

## 5. Décision d’architecture

Le centre de communication a été ajouté dans `apps.messaging`, en réutilisant :

- `DispatchPrivateStorage` et `file_metadata` pour les pièces jointes ;
- `target_recipients` pour les SC/GT ;
- `current_organisation_version` pour la cohérence Phoenix ;
- `console_required` et le groupe de console pour l’accès ;
- `AuditLog`/événements pour la traçabilité ;
- le design system `console-admin.css` et le gabarit `dashboard/console/base.html`.

Les commandes existantes restent disponibles. Une nouvelle commande `envoyer_communication` réutilise les mêmes services que l’interface, conformément à l’exigence « services métier communs ».

## 6. Conclusion de l’audit

L’existant fournissait des briques solides mais dispersées. Il ne permettait pas à un administrateur habilité de rédiger, vérifier, approuver, envoyer et archiver une communication institutionnelle complète depuis l’interface.

Le centre de communication comble ce manque sans remplacer les mécanismes de gouvernance, de numérotation ou de stockage privé déjà en place.
