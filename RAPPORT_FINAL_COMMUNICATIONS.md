# Rapport final — Centre de communication et d’archivage CNE-ITP

**Date :** 6 décembre 2026
**Branche :** `feature/centre-communication-admin-2026-12-06`
**Statut :** implémentation terminée, testée en base de test, **non déployée en production**.
**Engagement respecté :** aucun envoi collectif réel, aucun déploiement production.

## 1. Synthèse exécutive

Le centre de communication permet désormais à un administrateur habilité de :

- rédiger une communication institutionnelle ;
- choisir son type et un modèle documentaire ;
- joindre des PDF et autres pièces contrôlées ;
- sélectionner des destinataires à partir des données actives ;
- vérifier les retenus, exclusions, doublons et anomalies ;
- prévisualiser le message ;
- envoyer un test ;
- soumettre à approbation ;
- approuver ou renvoyer ;
- lancer un envoi collectif après confirmation ;
- suivre les résultats ;
- retrouver et exporter l’archive.

Le tout depuis la console CNE-ITP, sans passer par une commande `manage.py`.

## 2. Ce qui existait

- Modèles `CommuniqueOfficiel`, `CommuniqueEnvoi`, `CommuniqueSequence`.
- Moteur `InstitutionalDispatch` avec destinataires SC/GT, stockage privé, tentatives et relance.
- Commandes d’envoi techniques.
- API `POST /api/v1/communications/`.
- Console d’administration générique.
- Gouvernance Phoenix (versions, organes, mandats, affectations).
- Design system de la console.
- Référentiel documentaire `COUR-01`, `GUIDE-01`, `RAP-01`.

## 3. Ce qui a été réutilisé

| Brique existante | Réutilisation |
|---|---|
| `DispatchPrivateStorage` | stockage privé des pièces jointes |
| `file_metadata` | contrôle taille, MIME, signature, SHA-256 |
| `target_recipients` | destinataires réels des SC/GT |
| `current_organisation_version` | cohérence avec la version Phoenix active |
| `console_required`, groupe console | contrôle d’accès à l’interface |
| `CommuniqueOfficiel` et `CommuniqueSequence` | numérotation officielle |
| `Notification` | notification interne des destinataires |
| Celery / tâche de livraison | envoi asynchrone ou eager |
| `console-admin.css` et `console/base.html` | design system CNE-ITP |
| Référentiel documentaire | modèles `COUR-01`, `GUIDE-01`, `RAP-01` |

## 4. Ce qui a été ajouté

### 4.1 Modèles

- `CommunicationTemplate`
- `CommunicationCampaign`
- `CommunicationVersion`
- `CommunicationAttachment`
- `CommunicationRecipient`
- `CommunicationDeliveryAttempt`
- `CommunicationEvent`

Fichier : `apps/messaging/communication_models.py`.

### 4.2 Services

Fichier : `apps/messaging/communication_services.py`.

- résolution et rapport de destinataires ;
- déduplication et exclusions motivées ;
- soumission, approbation, rejet ;
- numérotation officielle conditionnelle ;
- envoi test ;
- envoi collectif avec confirmation ;
- livraison individualisée sans CC/BCC ;
- relance des seuls échecs ;
- archivage, recherche et export CSV.

### 4.3 Interface

Fichiers :

- `apps/messaging/communication_views.py`
- `apps/messaging/communication_forms.py`
- `apps/messaging/templates/messaging/console/*`
- `apps/messaging/templates/messaging/emails/communication.html`

Routes ajoutées dans `apps/dashboard/console_urls.py`, lien ajouté dans `dashboard/console/base.html`.

### 4.4 Commande

`apps/messaging/management/commands/envoyer_communication.py` réutilise les mêmes services que l’interface pour les opérations techniques.

### 4.5 Migrations

- `0010_communicationcampaign_communicationevent_and_more.py`
- `0011_seed_communication_templates.py`

## 5. Interfaces

| Interface | Usage |
|---|---|
| `/dashboard/administration/communications/` | tableau de bord et liste |
| `/communications/nouvelle/` | création |
| `/communications/<uuid>/` | suivi |
| `/communications/<uuid>/modifier/` | contenu |
| `/communications/<uuid>/destinataires/` | critères et contrôle |
| `/communications/<uuid>/pieces-jointes/` | pièces jointes |
| `/communications/<uuid>/apercu/` | aperçu e-mail |
| `/communications/<uuid>/test/` | envoi test |
| `/communications/<uuid>/soumettre/` | soumission |
| `/communications/<uuid>/approuver/` | approbation |
| `/communications/<uuid>/envoyer/` | envoi collectif |
| `/communications/archives/` | archives |
| `/communications/archives/export/` | export CSV |

## 6. Permissions

- Consultation et édition : permission d’ajout ou de modification de campagne.
- Approbation : `messaging.approve_communicationcampaign`.
- Envoi collectif : `messaging.send_communicationcampaign`.
- Archives et export : `messaging.archive_communicationcampaign` ou permission de gestion.
- Le groupe `Administrateurs CNE-ITP` reçoit les permissions applicatives via `sync_console_group`.
- L’auto-approbation est refusée sauf superutilisateur.
- Les destinataires ne peuvent pas consulter la liste nominative complète ; ils peuvent télécharger une pièce jointe qui leur a été adressée.

## 7. Sécurité et traçabilité

- Aucune adresse en `cc` ou `bcc` ; un seul destinataire par message.
- Confirmation explicite obligatoire pour l’envoi collectif.
- États distincts : brouillon, attente d’approbation, approuvé, file d’envoi, en cours, envoyé, partiel, échec.
- Le statut « Envoyé » n’est posé qu’après acceptation du fournisseur.
- Une version et un instantané du contenu sont figés avant l’envoi.
- La version envoyée est immuable.
- Les pièces jointes sont contrôlées, stockées en privé et archivées avec leur empreinte SHA-256.
- Chaque tentative d’envoi et chaque action sont historisées.
- La relance ne cible que les destinataires en échec.
- Aucun envoi réel n’a été effectué pendant les tests (backend `locmem`).

## 8. Tests

- `tests/test_communication_center.py` : **9 tests passés**.
- `apps/dashboard/test_console.py` : **13 tests passés**.
- `manage.py check` : aucune erreur.
- `makemigrations --check --dry-run` : aucun changement détecté.
- Un test préexistant dépendant d’une migration de données échoue uniquement avec `--no-migrations` ; ce n’est pas une régression du centre.

Détail : `TESTS_COMMUNICATIONS_ADMIN.md`.

## 9. Limites restantes

1. Pas de webhook de statut fournisseur : « Envoyé » signifie accepté par le SMTP, pas lu.
2. La validation d’adresse est syntaxique ; elle ne prouve pas l’existence de la boîte.
3. Le rendu e-mail doit encore être validé sur les principaux clients (Outlook, Gmail, mobile).
4. La sélection manuelle reste simple (identifiant ou adresse par ligne).
5. L’envoi réel dépend de la configuration SMTP de production.
6. Les migrations complètes du dépôt sont longues ; elles n’ont pas été rejouées intégralement dans cet environnement.
7. Aucun déploiement production n’a été effectué.

## 10. Procédure de mise en production recommandée

1. Sauvegarder la base et les médias privés.
2. Appliquer les migrations :

```bash
python manage.py migrate messaging
```

3. Vérifier la configuration SMTP (`EMAIL_*`, `DEFAULT_FROM_EMAIL`).
4. Configurer éventuellement `COMMUNICATION_TEST_EMAILS`.
5. Vérifier que le groupe `Administrateurs CNE-ITP` existe et que les permissions personnalisées sont présentes.
6. Vérifier que Celery et le broker sont opérationnels, ou activer `CELERY_TASK_ALWAYS_EAGER` pour un test contrôlé.
7. Créer une communication de test, envoyer un test vers une adresse interne, puis vérifier le suivi.
8. Ne lancer un envoi collectif réel qu’après validation explicite du responsable.

## 11. Conclusion

Le centre de communication est fonctionnel, intégré au design system CNE-ITP, testé sur les cas critiques et conçu pour préserver la traçabilité et la confidentialité. Il ne remplace pas les mécanismes existants : il les réutilise et les rend accessibles aux administrateurs habilités.

La fonctionnalité est prête pour une revue, une validation métier et une mise en production contrôlée. Aucun déploiement ni envoi collectif n’a été réalisé dans le cadre de cette mission.
