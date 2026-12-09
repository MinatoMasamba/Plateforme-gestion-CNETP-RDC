# Rapport — Agent intelligent de réponse aux e-mails CNE-ITP

Date : 2026-11-27

## 1. Objectif et périmètre

Ajouter, au-dessus de la messagerie existante, un **agent de réponse automatique
aux e-mails des experts** de la CNE-ITP. Aucune nouvelle messagerie, aucun
chatbot, aucune suppression du code existant. Règle absolue appliquée :
**adresse inconnue dans la base des experts = aucune réponse automatique.**

## 2. Composants existants conservés et réutilisés

| Composant existant | Usage dans l'agent e-mail |
| --- | --- |
| `apps/ia_agent/services/llm_client.py` | Appels DeepSeek (function calling) |
| `apps/ia_agent/tools/` (registre) | Registre partagé des outils |
| `apps/ia_agent/services/rag.py` | Recherche documentaire avec permissions |
| `apps/messaging/*` (SMTP, `DEFAULT_FROM_EMAIL`) | Envoi des réponses par e-mail |
| Modèles `Expert`, `User`, `Affectation*`, `Mandat*` | Résolution et données de l'expéditeur |
| `Reunion`, `Notification`, `CommuniqueOfficiel` | Outils de consultation |
| Django admin | Revue, validation et journalisation |
| Celery / Celery Beat | Relève périodique IMAP |

Aucun de ces modules n'a été modifié dans son comportement ; seule la
configuration globale a été étendue (nouvelle app, variables, tâche Beat).

## 3. Nouveaux composants (`apps/email_agent/`)

- **Modèles** : `EmailThread`, `InboundEmail`, `EmailReply`, `EmailAgentRun`.
  Migration `0001_initial` créée dans l'app propriétaire.
- **Réception** (`services/inbox.py`) : polling IMAP (`imaplib`, stdlib),
  analyse MIME (`email`), extraction texte/HTML, en-têtes normalisés,
  Message-ID de repli, détection des messages automatiques/bounces/no-reply.
- **Pipeline** (`services/pipeline.py`) : filtrage expéditeur → fil → agent →
  génération → contrôle de fiabilité → brouillon/envoi → journalisation.
- **Runner** (`services/runner.py`) : boucle tool-use DeepSeek avec l'identité
  de l'expéditeur ; historique du fil ; collecte des sources RAG.
- **Outils scopés `email`** (`tools.py`) : profil, affectations SC/GT, réunions,
  notifications, communiqués, recherche RAG, coordonnées support, procédures.
- **Classification** (`services/classify.py`) : 12 catégories, catégories
  sensibles, base de connaissances statique des procédures.
- **Réponse** (`services/reply.py`) : en-têtes `In-Reply-To`/`References`,
  idempotence (jamais deux réponses au même message), approbation/rejet.
- **Admin** : revue des brouillons (approuver/envoyer, rejeter), journal des
  traitements, consultation des e-mails et fils.
- **Tâches/commandes** : `tasks.poll_inbox`, `poll_inbox`, `email_agent_test`.

## 4. Fonctionnement

1. La relève IMAP récupère les messages non lus.
2. L'expéditeur est normalisé puis recherché dans `User.email` (insensible à la
   casse) ; un `Expert` **actif** est requis.
3. Les messages automatiques, bounces, adresses `no-reply` et messages de la
   plateforme sont ignorés sans réponse.
4. Le Message-ID garantit qu'un même message n'est traité qu'une fois.
5. L'agent consulte les outils (données de l'expéditeur uniquement) et le fil.
6. Un niveau de confiance et une catégorie sont calculés ; les catégories
   sensibles (jetons/financier) et les faibles confiances sont escaladées.
7. Selon le mode, la réponse est envoyée ou conservée en brouillon.

## 5. Modes

- `DISABLED` : aucune réponse (journalisation seule).
- `DRAFT` : brouillons soumis à validation humaine dans l'admin.
- `AUTO` : envoi direct uniquement pour les demandes non sensibles et de
  confiance suffisante.

## 6. Sécurité et confidentialité

- Aucun accès SQL arbitraire : uniquement des outils de consultation bornés.
- Les outils utilisent l'utilisateur **expéditeur** : pas d'accès aux données
  d'autres experts.
- Le contenu d'un e-mail est traité comme une donnée, jamais comme une
  instruction système (garde anti-injection dans le prompt).
- Coordonnées du support lues **exclusivement** depuis les variables `SUPPORT_*`.
- Aucun secret ni mot de passe n'est diffusé ; redirection vers la plateforme.
- WhatsApp : lien `wa.me` prérempli, vérifiable par l'expéditeur avant envoi.

## 7. Configuration (variables d'environnement)

`EMAIL_AGENT_MODE`, `EMAIL_AGENT_POLL_INTERVAL`, `EMAIL_AGENT_MIN_CONFIDENCE`,
`EMAIL_AGENT_SYSTEM_PROMPT_EXTRA`, `EMAIL_IMAP_HOST`, `EMAIL_IMAP_PORT`,
`EMAIL_IMAP_USE_SSL`, `EMAIL_IMAP_USER`, `EMAIL_IMAP_PASSWORD`,
`EMAIL_IMAP_MAILBOX`, `SUPPORT_NAME`, `SUPPORT_WHATSAPP`, `SUPPORT_PHONE`,
`SUPPORT_EMAIL`, `SUPPORT_HOURS`, `SUPPORT_SIGNATURE`.

## 8. Tests réalisés

`apps/email_agent/tests.py` — **20 tests** (tous verts) :
analyse MIME et Message-ID de repli ; expéditeur inconnu ignoré sans réponse ;
messages automatiques ignorés ; modes DISABLED/DRAFT/AUTO ; envoi effectif en
AUTO ; contestation financière maintenue en brouillon et escaladée ;
dédoublonnage par Message-ID ; idempotence de l'envoi ; approbation/envoi ;
classification ; heuristique de confiance ; lien WhatsApp ; garde d'injection ;
repli sans LLM ; validation du mode par défaut ; bloc d'escalade correct même
sans téléphone configuré ; commande de test forcée en DRAFT sans envoi.

Vérifications : `manage.py check`, `makemigrations --check` (aucun changement),
`ruff check apps/email_agent` (aucune erreur), suites `ia_agent` et
`messaging` rejouées sans régression.

## 9. Exploitation

- Relève manuelle : `python manage.py poll_inbox`
- Test sans IMAP : `python manage.py email_agent_test --scenario mot_de_passe`
  (ou `--unknown`, `--from … --subject … --body …`). La commande force `DRAFT`
  par défaut ; ajouter `--send` pour utiliser le mode `AUTO` (envoi réel).
- Activation : renseigner `EMAIL_IMAP_*`, `SUPPORT_*`, puis `EMAIL_AGENT_MODE`
  (commencer par `DRAFT`).

## 10. Fonctionnalités restant à implémenter

- **Apprentissage du style** à partir d'un corpus d'e-mails approuvés
  (l'infrastructure prompt est prête ; le corpus validé n'est pas fourni).
- **Base de connaissances administrable en base** (FAQ éditables) : la base
  statique et `EMAIL_AGENT_SYSTEM_PROMPT_EXTRA` existent ; un modèle FAQ dédié
  et son écran d'admin restent à ajouter.
- **Recherche sémantique** (embeddings) : le RAG actuel est lexical, isolé
  derrière `rag.search`, prêt à évoluer.
- **Réception webhook** (SendGrid/Postmark) : seul le polling IMAP est branché.
- **Métriques de résolution** agrégées : dérivables de `EmailAgentRun`, sans
  tableau de bord dédié pour l'instant.
