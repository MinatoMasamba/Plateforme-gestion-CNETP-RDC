# Audit des 15 améliorations — Plateforme CNE-ITP

**Date de l'audit :** 6 décembre 2026  
**Dépôt :** `MinatoMasamba/Plateforme-gestion-CNETP-RDC`  
**Révision auditée :** `26c38ccf` — `feat(messaging): ajouter le centre de communication et d archivage` (branche `feature/centre-communication-admin-2026-12-06`, socle commun `581276c9`)  
**Mode :** audit réalisé en lecture seule. Aucun code applicatif n'a été modifié pour produire ce rapport.  
**Correctif de branding :** le logo de la section 5 a été remplacé dans une livraison distincte du 6 décembre 2026, après autorisation.  
**Périmètre :** parcours experts, CTC, Comité de pilotage, Secrétariat technique v3 (ST v3), GED/codification, normes, documents, paiements, simulation, intégrations.

> **État de l'arbre de travail :** des fichiers `cne_itp_agent/*` sont modifiés ou non suivis par un autre intervenant. Ils n'ont pas été touchés. Ce rapport ne vaut pas validation de ces fichiers.

---

## 1. Méthode et limites

L'audit combine :

1. la lecture statique du code de la révision `26c38ccf` ;
2. l'inventaire des tests présents dans le dépôt ;
3. les résultats des campagnes ciblées déjà exécutées pendant la mission P0 (P0-2, P0-3, P0-4), sans relancer la suite complète ;
4. la vérification des permissions côté serveur et des points d'entrée UI.

**Limites :**

- la suite complète, les tests E2E navigateur, Flutter et `check --deploy` n'ont pas été exécutés dans cet audit ;
- le venv de test ne contient pas `livekit`, ce qui empêche certains tests de webhooks ;
- l'environnement `mon_env/` est corrompu et n'a pas été utilisé ;
- le disque est saturé, ce qui a empêché de rejouer certains tests ciblés (dont `tests/test_expert_organisation_update.py`) ; les résultats antérieurs sont signalés comme tels ;
- les points 05, 13 et 14 dépendent de décisions institutionnelles, juridiques ou de périmètre qui ne sont pas tranchées dans le dépôt.

**Règle d'évaluation :** un point n'est déclaré `IMPLÉMENTÉ` que si l'on dispose à la fois d'une UI accessible, d'un backend agissant, de permissions serveur et de tests. Une simple présence de modèle ou d'écran ne suffit pas.

---

## 2. Synthèse exécutive

- **Aucune des 15 améliorations ne peut être déclarée intégralement `IMPLÉMENTÉE`** au sens UI + backend + tests + permissions.
- **11 points sont partiels** : les briques existent, mais le parcours métier demandé est incomplet.
- **3 points sont absents** : actes de reprise/abrogation/modification, vente de normes, statut d'expert indépendant.
- **1 point reste à préciser** : les intégrations externes, dont l'intitulé manuscrit n'est pas exploitable tel quel.
- Les fonctions les plus proches d'un état complet sont : **la reprise après correction ST v3 (point 11)**, **le versionnage/diff (point 06)**, **la codification ST v3 (point 04)** et **la veille ISO/ACGT (point 15)**.
- **Écart transversal majeur, hors des 15 points :** le logo principal et les icônes PWA étaient les **armoiries de la RDC**, pas le logo CNE-ITP. **Corrigé dans la livraison de branding** : assets, icônes, textes alternatifs et cache. Voir section 5.

### Tableau de synthèse

| # | Amélioration attendue | État | Interface | Backend | Tests | Priorité | Preuves principales |
|---|---|---|---|---|---|---|---|
| 01 | Affectation d'un expert par l'autorité, avec validation | **PARTIEL** | Oui, mais auto-affectation | Oui, auto-affectation | Partiels (inscription, pas approbation) | P1 | `web/profile_update_views.py:131`, `api/v1/experts/views.py:331` |
| 02 | Historique des mouvements d'affectation | **PARTIEL** | Journal Phoenix ; pas de vue LEGACY unifiée | Phoenix : dates + source + journal ; LEGACY : suppression/recréation | Migration Phoenix couverte ; transfert LEGACY non couvert | P1 | `apps/governance/phoenix_models.py:228-285`, `:570`, `apps/governance/phoenix_expert_migration.py:369-405` |
| 03 | Espace de travail expert agrégé (guide, tâches, documents, votes, commentaires, notifications) | **PARTIEL** | Oui, dispersé | Oui, dispersé | Aucun test dédié au parcours agrégé | P2 | `templates/app/app.html:472-481`, `:2045`, `api/v1/norms/views.py:442`, `:479` |
| 04 | Codification et référence normative unifiées | **PARTIEL** | Oui, deux univers | Oui, deux circuits | Oui pour ST v3 | P1 | `api/v1/norms/views.py:116-141`, `apps/governance/st_ged.py:139` |
| 05 | Reprise, abrogation, modification (intégrale/partielle, dispositions) | **ABSENT** | Non | Non | Non | P1/P2 | `apps/norms/models.py:45`, `:100` |
| 06 | Versionnage et indice de révision | **PARTIEL** | Oui (versions, diff, restauration) | Oui, sans indice normatif | Oui | P2 | `apps/norms/models.py:222`, `api/v1/norms/views.py:420` |
| 07 | Vente de normes (catalogue, panier, commande) | **ABSENT** | Non (App Store = logiciels) | Non | Non | P3 | `apps/payments/models.py:9`, `:51`, `:100`, `apps/appstore/models.py:32` |
| 08 | Simulation métier complète (14 étapes) | **PARTIEL** | Oui | Oui | Oui (10 tests) | P3 | `apps/simulation/models.py:16`, `seed_simulations.py:8-135` |
| 09 | Renumérotation / code provisoire et officiel | **PARTIEL** | Non | Partiel (champ éditable) | Non | P2 | `api/v1/norms/serializers.py:181`, `:208` |
| 10 | Profil CTC complet | **PARTIEL** | Oui (COPIL/expert) | Oui | Partiels (annuaire, pas profil) | P2 | `web/pilotage_profile_views.py:17`, `templates/pilotage/profile.html:27-51` |
| 11 | Blocages et reprise après correction | **PARTIEL** (ST v3 quasi complet) | Oui | Oui | Oui pour ST v3 | P2 | `apps/governance/st_ged.py:109`, `tests/test_st_ged.py:263`, `:306` |
| 12 | « Mes normes » / inventaire par expert | **PARTIEL** | Non | Partiel (`my_documents`) | Non | P2 | `api/v1/norms/views.py:58-75`, `api/v1/documents/views.py:45` |
| 13 | Expert indépendant, sans structure | **ABSENT** | Non | Non | Non | P2/P3 | `apps/experts/models.py:42`, `web/forms.py:375` |
| 14 | Intégrations externes (intitulé à préciser) | **À PRÉCISER** | Oui | Oui | Partiels, pas d'E2E | P3 | `docs/ctc_settings_integrations.md:7-20`, `config/settings.py:355`, `:380`, `:396`, `apps/documents/drive_sync.py:64` |
| 15 | Espace ACGT / veille ISO | **PARTIEL** | Oui (widget ISO) | Oui | Aucun test dédié identifié | P2 | `web/ctc_views.py:55-63`, `:1247`, `templates/ctc/composants/widget_traduction_iso.html` |

**Décompte :** 0 `IMPLÉMENTÉ`, 11 `PARTIEL`, 3 `ABSENT`, 1 `À PRÉCISER`.

---

## 3. Détail par point

### 01 — Affectation d'un expert par l'autorité, avec validation

**Constat.** L'affectation existe, mais elle est **auto-administrée par l'expert**. Le formulaire de profil et l'API permettent de choisir le CTM et le ou les WG, puis d'appliquer immédiatement le changement.

**Preuves.**

- `web/profile_update_views.py:131` — `ExpertAffectationUpdateView`, route `profil/affectation/`.
- `web/profile_update_views.py:176` — suppression de toutes les `Affectation` existantes.
- `web/profile_update_views.py:178-199` — recréation immédiate des affectations et mise à jour de `expert.ctm`.
- `api/v1/experts/views.py:331` — `my_affiliation` ; suppression puis recréation aux lignes 359-370.
- `apps/governance/models.py:97` — `Affectation` sans statut de demande, sans approbateur, sans date d'effet.
- `templates/expert/profil/expert_profile_update.html:306` — l'UI annonce pourtant que « la déclaration d'affectation sera transmise pour examen ».

**Écart.** Il n'existe ni demande, ni validation par le chef de sous-commission/CTM, ni conservation de l'ancienne affectation jusqu'à décision. Le message UI est en contradiction avec le comportement réel.

**Risque.** Un expert peut se déplacer lui-même d'un CTM/WG à l'autre, ce qui affecte les droits, les dossiers et les votes. C'est un risque de gouvernance et d'audit.

**État :** `PARTIEL`. **Priorité :** P1.

---

### 02 — Historique des mouvements d'affectation

**Constat.** Le circuit Phoenix dispose d'un historique structuré et d'un journal de migration. Le circuit LEGACY, lui, détruit et recrée les affectations sans conserver les mouvements.

**Preuves.**

- `apps/governance/phoenix_models.py:228-285` — `AffectationSousCommission` : `status` (`MIGRATED`, `REVIEW`, `ENDED`, `CANCELLED`), `effective_from`, `effective_to`, `migration_reference`, `source_snapshot`, provenance CTM/WG.
- `apps/governance/phoenix_models.py:570` — `JournalMigration` : `before`, `after`, `reason`, `actor`, `mandate`, `created_at`, journal immuable.
- `apps/governance/phoenix_expert_migration.py:369-405` — clôture/reprise d'un lot avec conservation de l'historique.
- `apps/governance/models.py:97` — `Affectation` LEGACY sans dates de début/fin, sans statut, sans approbateur.
- `web/profile_update_views.py:176` et `api/v1/experts/views.py:359` — `delete()` puis `bulk_create()` dans le circuit LEGACY.
- `apps/experts/models.py:157` — `ProfileUpdateEvent` trace les transitions du **profil**, pas les mouvements d'affectation.

**Écart.** L'historique existe pour Phoenix, mais pas pour les transferts LEGACY auto-administrés. Il n'existe pas de vue unifiée « qui a affecté cet expert, quand, de quel CTM/WG vers quel CTM/WG, sur quelle décision ? » couvrant les deux circuits.

**État :** `PARTIEL`. **Priorité :** P1.

---

### 03 — Espace de travail expert agrégé

**Constat.** Les briques existent dans la SPA expert, mais restent séparées : éditeur, historique, tâches de WG, documents, votes, commentaires, cotisations, légistique, notifications, profil.

**Preuves.**

- `templates/app/app.html:472-481` — navigation Éditeur, Historique, Cotisations, Légistique, Notifications.
- `templates/app/app.html:2045` — `#wg-tasks-list` pour les livrables/tâches.
- `api/v1/sidebar/views.py:185` — `TaskDetailViewSet`.
- `api/v1/norms/views.py:442` — commentaires ; `:479` — vote.
- `apps/mobileapp/models.py:183` — `Notification`.
- `api/v1/documents/views.py:45` — `my_documents`.

**Écart.** Il n'y a pas de **guide de travail** ni de tableau « mes tâches » agrégé multi-WG. L'utilisateur doit naviguer entre modules ; aucune vue « Ma journée / Mon espace » ne synthétise les priorités.

**État :** `PARTIEL`. **Priorité :** P2.

---

### 04 — Codification et référence normative unifiées

**Constat.** Deux systèmes coexistent :

1. la référence `Norme.reference_number`, générée automatiquement dans l'ancien circuit ;
2. le code documentaire ST v3 `STGEDCode`, autorisé par le chef du pôle 2.

**Preuves.**

- `apps/norms/models.py:42` — `reference_number` unique.
- `api/v1/norms/views.py:116-141` — génération `FAMILLE-CAT-CTMx-XXXX` avec suffixe aléatoire.
- `api/v1/norms/serializers.py:208-217` — validation anti-doublon.
- `apps/governance/st_ged_models.py:13-19` — `STGEDCode` (`code` unique, `source_reference`, `approved_by`).
- `apps/governance/st_ged.py:139` — `approve_code`, réservé à l'autorité ST-V3-10.
- `apps/governance/st_ged.py:509` — `codification_analysis` (doublons, conflits, format, tome).
- `apps/governance/st_ged.py:16` — `TOMES`.
- `tests/test_st_ged.py` — couverture du circuit documentaire ST v3.

**Écart.** Les deux circuits ne sont pas unifiés : le code ST v3 n'écrase pas et ne réattribue pas la référence normative. Une norme peut donc avoir une référence « historique » et un code documentaire différents, sans règle de correspondance unique.

**État :** `PARTIEL`. **Priorité :** P1.

---

### 05 — Reprise, abrogation, modification (intégrale/partielle, dispositions)

**Constat.** Le modèle `Norme` ne porte que des champs génériques d'origine et de date d'adoption. Aucun acte juridique de reprise, d'abrogation ou de modification n'est modélisé.

**Preuves.**

- `apps/norms/models.py:45` — `source_reference`.
- `apps/norms/models.py:100` — `adoption_date`.
- Aucun modèle de type `NormeActe`, `NormeReprise`, `NormeModification` ou `NormeDispositionImpact` dans `apps/norms/models.py`.
- Aucun champ `integrale` / `partielle`, ni table des dispositions conservées, adaptées ou exclues.

**Écart.** Impossible de savoir si une norme en remplace une autre, si la reprise est totale ou partielle, et quelles dispositions survivent.

**État :** `ABSENT`. **Priorité :** P1/P2, avec validation juridique.

---

### 06 — Versionnage et indice de révision

**Constat.** Le versionnage éditorial est solide : versions, diff, restauration. En revanche, il n'existe pas d'**indice de révision normatif** (A, B, C, etc.) ni de lien entre une version et un acte d'adoption/adaptation.

**Preuves.**

- `apps/norms/models.py:222` — `NormeVersion`, `version_number`.
- `api/v1/norms/views.py:349` — `create_version`.
- `api/v1/norms/views.py:420` — `history`.
- `api/v1/norms/views.py` — `rollback-version`, `diff`.
- `templates/app/app.html:7571` et `templates/app/composants/version_history.html` — UI versions/diff.
- `apps/amendments/models.py:7-56` — `Amendement` (section, `old_text`, `proposed_text`, statut) et votes ; les amendements sont versionnés, mais ne constituent pas un dossier complet d'adaptation d'une norme adoptée.
- `tests/test_supervision_history.py:19,38`, `tests/test_st_ged.py:228` et `tests/test_norme_diff.py` — tests de version/diff/restauration/amendements.
- Aucun champ `revision_index` sur `Norme` ; le champ `revision` existant appartient à `ExpertResource` (`apps/norms/models.py:26`), pas à la norme.

**Écart.** La version est un numéro de travail, pas un indice de révision opposable. Les amendements couvrent des modifications ponctuelles, mais il n'existe pas d'historique complet des motifs d'adaptation, des annexes versionnées et de la décision d'adoption.

**État :** `PARTIEL`. **Priorité :** P2.

---

### 07 — Vente de normes

**Constat.** Le module `apps/payments` gère les cotisations, paiements, jetons de présence et reçus. Il ne contient ni catalogue de normes, ni prix, ni panier, ni commande, ni droit d'accès payant.

**Preuves.**

- `apps/payments/models.py:9` — `Cotisation`.
- `apps/payments/models.py:51` — `Paiement`.
- `apps/payments/models.py:100` — `JetonPresence`.
- `apps/appstore/models.py:32` — `SoftwareApp` : l'App Store distribue des **logiciels**, pas des normes.
- Aucun modèle de catalogue, panier, commande, ligne de commande ou licence de norme dans `apps/payments` ni dans `apps/appstore`.

**Écart.** La vente de normes est un module métier à créer. Elle nécessite une décision commerciale et juridique (prix, TVA, facturation, licences, téléchargement).

**État :** `ABSENT`. **Priorité :** P3.

---

### 08 — Simulation métier complète (14 étapes)

**Constat.** L'application `apps/simulation` est fonctionnelle : scénarios, sessions solo/équipe, participants, actions, isolation. Mais les scénarios seedés comportent **3 étapes chacun**, pas les 14 étapes détaillées attendues.

**Preuves.**

- `apps/simulation/models.py:16` — `SimulationScenario`.
- `apps/simulation/models.py:33` — `steps = models.JSONField(...)`.
- `apps/simulation/management/commands/seed_simulations.py:8-135` — 4 scénarios, 3 étapes par scénario.
- `apps/simulation/tests.py` — 10 tests.
- `apps/simulation/views.py`, templates et urls montés.

**Écart.** Le moteur est prêt, mais le contenu pédagogique et le découpage en 14 étapes restent à définir et à saisir.

**État :** `PARTIEL`. **Priorité :** P3.

---

### 09 — Renumérotation / code provisoire et officiel

**Constat.** La référence est modifiable via le serializer, mais il n'existe pas d'action dédiée de renumérotation, ni d'historique des références, ni de statut provisoire/officiel.

**Preuves.**

- `api/v1/norms/serializers.py:181` — `reference_number` accepté en création/mise à jour.
- `api/v1/norms/serializers.py:208` — validation anti-doublon.
- `api/v1/norms/views.py` — aucune action `renumber`, `renumerotation` ou `officialize`.
- `apps/governance/st_ged.py:139` — `STGEDCode` est un code documentaire séparé, qui ne remplace pas `Norme.reference_number`.
- `apps/governance/management/commands/finaliser_wg_rapport.py` — renumérotation des WG, sans rapport avec la référence normative.

**Écart.** Une référence officielle peut être modifiée sans trace, ce qui casse les citations, les liens et les archives. Il manque une référence immuable, un alias et un journal de renumérotation.

**État :** `PARTIEL` / backend uniquement. **Priorité :** P2.

---

### 10 — Profil CTC complet

**Constat.** Il existe un profil COPIL (`pilotage/profile.html`) qui affiche le mandat en lecture seule, et un profil expert qui permet de modifier les informations personnelles, le CV et l'affectation. Il n'existe pas de **profil CTC dédié** regroupant sous-rôle, pôle, mandat, examens assignés, permissions et activité.

**Preuves.**

- `web/pilotage_profile_views.py:17` — `pilotage_profile`.
- `templates/pilotage/profile.html:27-41` — identité, poste, mandat, structure ; `:46-51` — formulaire d'informations personnelles.
- `templates/pilotage/profile.html:41` — le poste et les habilitations ne sont pas modifiables depuis ce profil.
- `web/profile_update_views.py:56` — `ExpertProfileUpdateView` (profil expert).
- `web/ctc_views.py` — le contexte CTC calcule les sous-rôles, mais aucune page profil CTC ne les synthétise.
- `tests/test_expert_organisation_update.py:29-50` — scénario de mise à jour d'organisation ; l'audit précédent le signale en échec (400 au lieu de 302). Il n'a pas pu être rejoué ici à cause de la saturation du disque : résultat à reconfirmer.

**Écart.** Un membre CTC ne dispose pas d'une vue unique « Mon profil CTC » avec ses habilitations effectives et ses examens en attente.

**État :** `PARTIEL`. **Priorité :** P2.

---

### 11 — Blocages et reprise après correction

**Constat.** Le circuit ST v3 est le plus avancé : blocages explicites, anomalies, confirmation/retour pour correction, file de travail et tests. Le circuit LEGACY rejette un toilettage et remet la norme en revue interne, mais sans boucle formelle de reprise.

**Preuves.**

- `apps/governance/st_ged.py:109` — `blockers` (réception, rapport, origine SC/GT, code autorisé, anomalies).
- `apps/governance/st_ged_models.py:50` — `STGEDConfirmation` avec `CONFIRMED` / `RETURNED`.
- `apps/governance/st_ged_models.py:58` — `STGEDAnomaly` avec résolution.
- `templates/ctc/app/components/ged_workspace.html:116` — filtre « Anomalies » ; `:244` — « Demander une correction ».
- `tests/test_st_ged.py:263` — une anomalie bloque l'indexation.
- `tests/test_st_ged.py:306` — une version retournée peut être corrigée sans effacer la décision.
- `tests/test_st_ged.py:358` — la file devient prête quand rapport et code existent.
- `api/v1/validation/views.py:423` — `reject_review` (LEGACY) ; `:446` — remet la norme en `INTERNAL_REVIEW`.

**Écart.** Pour ST v3, le parcours est quasi complet. Pour LEGACY, il manque un statut/endpoint de resoumission et des tests de reprise. L'item global reste donc partiel.

**État :** `PARTIEL` (ST v3 quasi `IMPLÉMENTÉ`). **Priorité :** P2.

---

### 12 — « Mes normes » / inventaire par expert

**Constat.** Il n'existe pas d'endpoint « mes normes ». Le queryset des normes est filtré par périmètre CTM. Les documents personnels disposent, eux, de `my_documents`.

**Preuves.**

- `api/v1/norms/views.py:58-75` — `get_queryset` filtre selon le scope CTM de l'utilisateur.
- `api/v1/documents/views.py:45` — `my_documents`.
- `templates/app/composants/version_history.html` — l'historique est celui d'une norme sélectionnée (`initHistoryModule(normeId)`), pas un inventaire transversal.
- Aucun endpoint `my_norms`, `mes_normes` ou `inventory` dans `api/v1/norms/views.py`.

**Écart.** Un expert ne peut pas voir en une vue « toutes les normes sur lesquelles je travaille / j'ai voté / j'ai commenté / je suis affecté ».

**État :** `PARTIEL` / backend uniquement pour les documents. **Priorité :** P2.

---

### 13 — Expert indépendant, sans structure

**Constat.** La structure est obligatoire et protégée. Aucun statut « expert indépendant » n'existe.

**Preuves.**

- `apps/experts/models.py:42` — `structure = ForeignKey(..., on_delete=PROTECT)` sans `null=True`.
- `web/forms.py:375` — `structure` est un `ModelChoiceField` du formulaire d'inscription.
- `apps/experts/management/commands/seed_official_structures.py:28,107` — les structures officielles, dont l'ACGT, sont seedées.
- Aucun champ `independent`, `freelance` ou `sans_structure` dans `apps/experts/models.py`.

**Écart.** Un expert non rattaché à une structure officielle ne peut pas être enregistré. Le besoin doit être confirmé : s'agit-il d'un expert individuel, d'un consultant, ou d'un membre d'une structure non encore seedée ?

**État :** `ABSENT` pour le statut indépendant ; volet institutionnel **À PRÉCISER**. **Priorité :** P2/P3.

---

### 14 — Intégrations externes (intitulé à préciser)

**Constat.** L'intitulé manuscrit n'est pas exploitable. L'hypothèse la plus probable est une **référence ou une synchronisation externe** (ISO ou autre source normative). Les intégrations réellement présentes dans le code sont : LiveKit (visioconférence), Google Drive (synchronisation documentaire), Gemini/IA (brouillons), SMTP (email), Twilio/WhatsApp (messagerie).

**Preuves.**

- `docs/ctc_settings_integrations.md:7-20` — état des services CTC ; la « synchronisation ISO automatique » est explicitement **non disponible** et Google Drive est documenté séparément.
- `docs/ctc_settings_integrations.md:26-39` — Drive : dossier dédié, activation réservée aux postes IT, désactivé par défaut.
- `config/settings.py:355-359` — SMTP.
- `config/settings.py:380-384` — LiveKit.
- `config/settings.py:396-398` — Twilio/WhatsApp.
- `config/settings.py:48` — `apps.gemini_drafts`.
- `apps/documents/drive_sync.py:64-121` — Google Drive.
- `requirements.txt:47` — `livekit-api` ; `:52` — `twilio`.
- `config/settings_test.py:46-48,72-75` — désactivation des intégrations en test.
- Les webhooks LiveKit ne sont pas couverts par le venv de test actuel (`ModuleNotFoundError: livekit`).

**Écart.** Il faut confirmer de quelle intégration parle l'item 14. Aucune intégration n'est validée de bout en bout dans cet audit.

**État :** `À PRÉCISER`. **Priorité :** P3.

---

### 15 — Espace ACGT / veille ISO

**Constat.** L'ACGT est bien prise en compte : structure officielle, rôle `veille_acgt`, examen `ISOReview`, widget de traduction/alignement ISO, action serveur avec contrôle de rôle, poste de pilotage ACGT. Il manque un espace ACGT dédié et des tests dédiés.

**Preuves.**

- `apps/experts/management/commands/seed_official_structures.py:28,107` — ACGT.
- `apps/governance/st_matrix.py:39` — `veille_acgt`.
- `web/ctc_views.py:55-63` — `ISO_EXPERT` + structure `ACGT` → `veille_acgt`.
- `web/ctc_views.py:452` — `veille_acgt` → `ISOReview`.
- `web/ctc_views.py:1247` — `CTCReviewActionView` ; contrôle du sous-rôle et du statut `MULTI_REVIEW`.
- `templates/ctc/composants/widget_traduction_iso.html` — formulaire d'acceptation/refus avec observations.
- `apps/validation/models.py:45` — `ISOReview`.
- `apps/governance/management/commands/seed_pilotage_postes.py:95` — poste ACGT.
- Aucun test dédié `ISOReview` / `veille_acgt` n'a été identifié dans la révision auditée.

**Écart.** L'ACGT est un **sous-rôle du CTC**, pas un espace autonome. Les examens ISO sont accessibles via le widget CTC, sans tableau de bord ACGT, sans indicateurs de veille et sans tests de non-régression dédiés.

**État :** `PARTIEL`. **Priorité :** P2.

---

## 4. Fonctionnalités opérationnelles, partielles, absentes

### Opérationnelles (utilisables, mais pas « 15 points complets »)

- Édition et versionnage des normes, diff et restauration.
- GED ST v3 : réception, rapport, code documentaire, indexation, confirmation/retour, anomalies.
- Examens CTC parallèles, dont l'examen ISO.
- Simulations (moteur et 4 scénarios de 3 étapes).
- Cotisations, paiements, jetons, reçus.
- Notifications, messagerie, visioconférence LiveKit (sous réserve de configuration).
- Synchronisation Google Drive.

### Partielles

- Affectation expert (auto-service au lieu d'un circuit d'approbation).
- Historique des affectations (Phoenix journalisé, LEGACY destructif).
- Espace expert (modules dispersés, pas de guide ni d'agrégation).
- Codification (deux circuits non unifiés).
- Versionnage (pas d'indice de révision normatif).
- Simulation (pas les 14 étapes).
- Renumérotation (champ modifiable, pas d'action ni d'historique).
- Profil CTC (pas de vue dédiée).
- Reprise après correction (ST v3 quasi complet, LEGACY incomplet).
- « Mes normes » (pas d'endpoint).
- ACGT/veille ISO (sous-rôle, pas d'espace dédié, pas de tests).

### Interfaces sans backend complet

- Le message du formulaire d'affectation annonce une transmission pour examen, alors que l'application est immédiate (`templates/expert/profil/expert_profile_update.html:306` vs `web/profile_update_views.py:176`).
- Certaines actions de l'espace expert s'appuient sur des modules dispersés ; il n'y a pas de vue agrégée serveur.

### Backend sans interface dédiée

- `my_documents` existe, mais pas `my_norms`.
- `STGEDCode` et `codification_analysis` existent, mais la référence normative n'est pas réattribuée.
- `ISOReview` et `CTCReviewActionView` existent, mais pas d'espace ACGT dédié.
- Les intégrations LiveKit/Drive/Gemini/Twilio existent côté configuration et services, sans E2E.

### Absentes

- Actes de reprise/abrogation/modification et dispositions impactées.
- Vente de normes.
- Statut d'expert indépendant.

### À préciser

- Intégration externe visée par l'item 14.
- Périmètre exact de l'expert indépendant (point 13).
- Règles juridiques de reprise/abrogation (point 05).
- Politique commerciale de vente des normes (point 07).

---

## 5. Écart transversal : identité visuelle et logo (corrigé)

**Constat historique (révision `26c38ccf`).** Le logo principal du portail, des barres supérieures, des icônes PWA et de l'application Flutter était l'**armoirie de la République Démocratique du Congo**, et non le logo de la CNE-ITP.

**Preuves historiques.**

- `templates/composants/logo_block.html:8` — `img/logo-cnetp.png`, `alt="République Démocratique du Congo"`.
- `templates/app/app.html:453,544` — même logo, même alt.
- `templates/ctc/*`, `templates/expert/*`, `templates/ia_agent/*`, `templates/pilotage/*` — même logo dans les barres et les pages.
- `web/static/dist/sw.js:6-8` — mise en cache de `logo-cnetp.png`, `logo-cnetp-192.png`, `logo-cnetp-512.png`.
- `web/static/dist/manifest.json` et `web/static/dist/app-manifest.json` — icônes `android-chrome-192x192.png` et `android-chrome-512x512.png`.
- `flutter_app/assets/img/logo-cnetp.png` — même fichier que le logo erroné.

**Identification par empreintes (avant correction).**

- `templates/static/img/logo-cnetp.png` : `09c9fd8061d20e16d4895ecb1c3e55d8d83c13dd7d1b62eae041be3e77f8ade1` (720×726).
- `web/static/dist/img/logo-cnetp.png` et `flutter_app/assets/img/logo-cnetp.png` : **même empreinte**.
- `android-chrome-192x192.png` : même empreinte que `logo-cnetp-192.png` (`d347f15b...`).
- `android-chrome-512x512.png` : même empreinte que `logo-cnetp-512.png` (`89f2138a...`).
- `logo-cne-itp-splash.png` : logo CNE-ITP correct, mais 1254×1254 et 1,25 Mo ; utilisé uniquement par l'animation d'ouverture.
- Logo fourni par la présidence : `/sdcard/Download/logo_CNE_ITP.png`, 600×600, SHA-256 `ac31e04c5310693b4040d932cbe17807129061c639383f0da4a08151bdc3851e`.

**Correction appliquée (livraison de branding du 6 décembre 2026).**

- Source : logo CNE-ITP fourni par la présidence, 600×600 RGBA.
- Remplacé : `templates/static/img/logo-cnetp.png`, `web/static/dist/img/logo-cnetp.png`, `flutter_app/assets/img/logo-cnetp.png` — 600×600, SHA-256 `ca5661c174c2156f16c547a96874d3c2e62d27feafe08c31b9714b833bbcf56a`.
- Régénéré : favicon 16/32, apple-touch 180, `android-chrome` 192/512, `logo-cnetp` 192/512, icônes Flutter web 192/512 et maskables 192/512, mipmaps Android 48/72/96/144/192.
- `logo-cnetp-192.png` : SHA-256 `83a1c6fb61777e35d9bdc987f637c577e652c6f51aec615dacccc7e0515c7a51`.
- `logo-cnetp-512.png` : SHA-256 `4208c588fe523002125364309275cb3cc1e6fa564e4d16da60d3294fe53e1dc5`.
- Textes alternatifs corrigés dans 22 templates : `alt="Logo CNE-ITP"`.
- Manifestes PWA mis à jour avec `?v=20261206-brand-2` ; service worker passé à `cnetp-portail-v8`.
- Splash `logo-cne-itp-splash.png` conservé : déjà correct (`3a9061ed...`).

**Risque résiduel.** Validation visuelle des écrans, des icônes installées et de l'application Flutter à refaire ; un test automatique d'empreinte reste à ajouter pour empêcher le retour des armoiries. Les navigateurs peuvent conserver l'ancien logo jusqu'au rechargement ou à la mise à jour du service worker.

---

## 6. Risques et points de vigilance

1. **Gouvernance des affectations** : auto-affectation immédiate, sans approbation ni historique (points 01-02). Risque élevé.
2. **Références normatives** : double circuit et référence modifiable sans trace (points 04, 09). Risque de citations erronées et de doublons.
3. **Reprise/abrogation** : absence de modèle juridique (point 05). Risque de sécurité juridique.
4. **Identité visuelle** : logo corrigé dans la livraison de branding (section 5) ; validation visuelle et test d'empreinte restants.
5. **Circuit LEGACY vs ST v3** : les rôles, statuts et identifiants ne sont pas équivalents. Ne pas transposer les permissions sans matrice dédiée.
6. **Tests** : la suite complète et les E2E ne sont pas validés dans cet audit ; `livekit` manque dans le venv de test.
7. **Environnement** : `mon_env/` est corrompu ; ne pas l'utiliser ni le committer.
8. **Arbre de travail** : présence de fichiers d'un autre intervenant dans `cne_itp_agent/` ; ne pas les inclure dans un commit sans accord.

**Défauts d'habilitation et de périmètre signalés par l'audit précédent, non rejoués ici à cause du disque plein :**

- `tests/test_expert_organisation_update.py:29-50` — `test_expert_can_classify_existing_group` renverrait 400 au lieu de 302 ; point 10.
- `tests/test_organisation_management.py:78-93` — `test_president_management_does_not_allow_cross_version_edits_or_suspended_profiles` renverrait 200 au lieu de 404 ; isolation inter-version (`apps/governance/phoenix_runtime.py:11-27`).
- `tests/test_supervision_history.py:72-96` — `test_ctm_graphs_and_journal_are_scoped` renverrait 302 au lieu de 200 ; console CTM redirigée (`web/pilotage_views.py:1680-1704`).

Ces trois points doivent être reconfirmés et corrigés avant de considérer les lots 10, 11 et la supervision comme stabilisés.

---

## 7. Réponse à la question finale

**Ces améliorations sont-elles déjà intégrées, incomplètes, ou à développer ?**

- **Déjà intégrées et utilisables, mais pas au niveau « 15 points » :** versionnage/diff, GED ST v3, examens CTC (dont ISO), simulations (moteur), paiements de cotisations.
- **Incomplètes, à consolider :** 01, 02, 03, 04, 06, 08, 09, 10, 11, 12, 15.
- **À développer comme nouveaux modules :** 05 (actes de reprise/abrogation/modification), 07 (vente de normes), 13 (expert indépendant).
- **À clarifier avant développement :** 14 (intégration externe visée), 13 (statut indépendant), 05 (règles juridiques), 07 (modèle commercial).
- **Écart critique hors liste :** logo principal et icônes PWA corrigés dans la livraison de branding ; reste la validation visuelle et le test d'empreinte.

**Conclusion.** Le socle est riche : la plateforme dispose déjà de nombreux modules opérationnels. Mais les 15 améliorations, prises comme exigences fonctionnelles complètes, ne sont pas encore satisfaites. Le plan d'implémentation associé (`PLAN_IMPLEMENTATION_15_AMELIORATIONS.md`) propose de sécuriser d'abord la gouvernance, l'identité visuelle étant corrigée, puis de compléter les parcours, et enfin de développer les modules nécessitant des décisions institutionnelles ou commerciales.

---

## 8. Annexes — commandes et références utiles

**Révision :**

```bash
git log --oneline -3
# 26c38ccf feat(messaging): ajouter le centre de communication et d archivage
# 581276c9 feat(meetings): lier le vote de reunion a la norme et brancher les telechargements
# a37d7d2b docs: rapport de travaux du 2 decembre 2026
```

**Tests ciblés déjà exécutés pendant la mission P0 :**

- `apps/meetings/test_pv_pdf.py` : 2 tests.
- `apps/meetings/test_reunion_vote_norme.py` : 5 tests.
- `apps/experts/test_registration_ctm.py` : 3 tests.
- `apps/simulation/tests.py` : 10 tests.
- Régressions ciblées : 20 tests.
- Échecs connus : 3 tests de webhooks LiveKit, à cause de `ModuleNotFoundError: livekit` dans le venv de test.
- Certains tests ciblés n'ont pas pu être rejoués dans cet audit à cause du disque plein (64 Mo libres au moment de l'essai). Les résultats signalés par l'audit précédent sont explicitement marqués « à reconfirmer ».

**Fichiers de référence :**

- `apps/norms/models.py`, `api/v1/norms/views.py`, `api/v1/norms/serializers.py`
- `apps/governance/models.py`, `apps/governance/st_ged.py`, `apps/governance/st_ged_models.py`, `apps/governance/st_matrix.py`
- `apps/experts/models.py`, `web/forms.py`, `web/profile_update_views.py`, `api/v1/experts/views.py`
- `apps/validation/models.py`, `api/v1/validation/views.py`
- `apps/payments/models.py`, `apps/documents/views.py`, `apps/documents/drive_sync.py`
- `apps/simulation/`, `tests/test_st_ged.py`, `tests/test_supervision_history.py`
- `templates/app/app.html`, `templates/ctc/`, `templates/pilotage/`, `templates/composants/logo_block.html`

---

*Rapport produit en lecture seule. Aucun commit ni push effectué.*
