# Plan d'implémentation des 15 améliorations — CNE-ITP

**Date :** 6 décembre 2026  
**Révision de référence :** `26c38ccf`  
**Document associé :** `AUDIT_15_AMELIORATIONS_CNE_ITP.md`  
**Objet :** transformer l'audit en lots livrables, testables et priorisés.

---

## 1. Principes directeurs

1. **Pas de « big bang ».** Les circuits `LEGACY` et `ST v3/PHOENIX` restent séparés tant que leurs statuts, rôles et permissions ne sont pas formellement alignés.
2. **La permission est serveur.** Aucune habilitation ne doit dépendre uniquement d'un bouton ou d'un écran.
3. **Aucune suppression d'historique.** Les affectations, références, versions et décisions doivent être traçables. On clôture, on ne supprime pas.
4. **Migrations réversibles et testées.** Chaque lot comporte une migration, une stratégie de reprise et des tests de non-régression.
5. **Feature flags.** Les nouveaux parcours sont activables par rôle et par circuit pour permettre un déploiement progressif.
6. **Un lot = UI + backend + permissions + tests + critères d'acceptation.** Un lot sans tests n'est pas terminé.
7. **Ne pas mélanger les décisions.** Les points 05, 07, 13 et 14 nécessitent des arbitrages externes ; ils ne doivent pas bloquer les lots P1.

---

## 2. Décisions à prendre avant de coder

| Sujet | Décision attendue | Responsable | Impact |
|---|---|---|---|
| Logo | Autorisation de remplacer les armoiries RDC par le logo CNE-ITP fourni | Présidence / Communication | **Réalisé** : assets, PWA, Flutter, documents et cache mis à jour |
| Affectation | Qui approuve ? Chef de SC, président CTM, coordonnateur CTC, ou plusieurs niveaux ? | Direction / Gouvernance | Lot A1 |
| Référence normative | Format officiel, moment du passage provisoire → officiel, règles d'alias | Direction technique / ST v3 | Lot A2 |
| Reprise/abrogation | Doctrine juridique, types d'actes, dispositions impactées | Juridique / Direction | Lot C1 |
| Vente de normes | Prix, licences, TVA, facturation, accès au téléchargement | Direction / Finance | Lot C2 |
| Expert indépendant | Statut autorisé ? Conditions ? Impact sur les quotas et les votes ? | Gouvernance | Lot C3 |
| Intégration externe | Quelle intégration l'item 14 vise-t-il exactement ? | Commanditaire | Lot C4 |

---

## 3. Vue d'ensemble des lots

| Lot | Points | Objectif | Priorité | Dépendances | Estimation indicative |
|---|---|---|---|---|---|
| A0 | 10, 11 | Corriger les régressions d'habilitation et de périmètre signalées | P1 | Rejeu des tests | 2-4 j |
| A1 | 01, 02 | Circuit d'affectation avec approbation et historique | P1 | Décision « qui approuve » | 6-10 j |
| A2 | 04, 09 | Référence normative fiable, renumérotation tracée | P1 | Décision format | 6-9 j |
| A3 | 11 | Reprise après correction LEGACY | P2 | A1/A2 non bloquants | 2-4 j |
| A4 | Transversal | Remplacement du logo et des icônes | P1 | **Réalisé** | 0 j |
| B1 | 03, 12 | « Mon espace » et « Mes normes » | P2 | A1 (affectations fiables) | 8-12 j |
| B2 | 04, 06 | Codification unifiée et indice de révision | P2 | A2 | 8-12 j |
| B3 | 10 | Profil CTC complet | P2 | A1, B1 | 4-6 j |
| B4 | 15 | Espace ACGT / veille ISO | P2 | B1 | 4-6 j |
| B5 | 08 | Simulation en 14 étapes | P3 | Contenu métier | 3-5 j |
| C1 | 05 | Actes de reprise/abrogation/modification | P1/P2 | Décision juridique | 10-15 j |
| C2 | 07 | Vente de normes | P3 | Décision commerciale | 15-25 j |
| C3 | 13 | Expert indépendant | P2/P3 | Décision institutionnelle | 5-8 j |
| C4 | 14 | Intégration externe à préciser | P3 | Clarification | 5-10 j |

**Total indicatif :** environ 80-130 jours-homme, hors décisions externes et hors E2E complet.

---

## 4. Groupe A — Sécuriser et consolider l'existant (P1)

### A0 — Corriger les régressions d'habilitation et de périmètre signalées

**Objectif.** Rejouer et corriger les trois défauts signalés par l'audit précédent avant d'empiler de nouvelles fonctionnalités.

**Périmètre.**

- `tests/test_expert_organisation_update.py:29-50` — mise à jour d'organisation : 400 au lieu de 302.
- `tests/test_organisation_management.py:78-93` — isolation inter-version : 200 au lieu de 404 (`apps/governance/phoenix_runtime.py:11-27`).
- `tests/test_supervision_history.py:72-96` — console CTM : 302 au lieu de 200 (`web/pilotage_views.py:1680-1704`).

**Actions.**

1. Rejouer les trois tests sur une base fraîche.
2. Corriger le code ou requalifier le test si le comportement attendu a changé, avec décision écrite.
3. Vérifier les permissions serveur des trois parcours.
4. Ajouter un test de non-régression pour chaque correction.

**Critères d'acceptation.**

- Les trois tests passent, ou leur remplacement est explicitement validé.
- Aucune régression sur les profils, versions d'organisation et vues CTM.

---

### A1 — Affectation expert avec approbation et historique (points 01, 02)

**Objectif.** Passer d'une auto-affectation immédiate à un circuit « demande → validation → application », avec conservation de l'historique.

**Modèles.**

- `AffectationRequest`
  - `expert` (FK), `requested_ctm` (FK), `requested_wgs` (M2M `WG`)
  - `status` : `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`
  - `requested_by`, `requested_at`, `decided_by`, `decided_at`, `decision_comment`
  - `previous_snapshot` (JSON) pour conserver l'état avant demande
- `AffectationHistory`
  - `expert`, `ctm`, `wg`, `action` (`REQUESTED`, `APPROVED`, `REJECTED`, `STARTED`, `ENDED`, `CANCELLED`)
  - `actor`, `created_at`, `request` (FK nullable), `source` (`SELF`, `AUTHORITY`, `MIGRATION`)
- Option recommandée : ajouter `effective_from`, `effective_to` et `is_active` à `Affectation`, et **ne plus supprimer** les lignes.
- Réutiliser les acquis Phoenix : `AffectationSousCommission` (`apps/governance/phoenix_models.py:228-285`) et `JournalMigration` (`:570`) fournissent déjà statut, dates, provenance et journal immuable. Le lot doit aligner le LEGACY sur ce niveau de preuve, pas réinventer un journal parallèle.

**Workflow.**

1. L'expert soumet une demande ; aucune affectation active n'est modifiée.
2. Un approbateur habilité reçoit la demande.
3. En cas d'approbation : clôture des affectations actives, création des nouvelles, mise à jour de `expert.ctm`, journalisation, tout en une transaction.
4. En cas de refus : l'affectation active reste inchangée ; le motif est conservé.
5. L'expert peut annuler une demande en attente.
6. Un administrateur peut forcer une affectation avec motif et journalisation.

**Permissions.**

- `expert` : créer/annuler sa propre demande, consulter son historique.
- `chef_sc` / `president_ctm` / `coordonnateur_ctc` : approuver/refuser dans leur périmètre.
- `admin` : override avec motif.
- Refus serveur si l'expert n'est pas dans le périmètre de l'approbateur.

**UI.**

- Profil expert : affectation actuelle en lecture seule, bouton « Demander un changement », statut de la demande.
- File d'approbation : `/profil/affectations/a-valider/` ou espace CTC.
- Frise historique : date, acteur, ancien → nouveau, décision.

**Tests.**

- Une demande seule ne modifie pas `Affectation` ni `Expert.ctm`.
- Approbation : anciennes affectations clôturées, nouvelles créées, historique complet.
- Refus : aucune modification.
- Annulation : aucune modification.
- Règle « un seul WG sauf bureau » maintenue.
- Permissions : un expert ne peut pas approuver ; un approbateur hors périmètre est refusé.
- Atomicité : une erreur ne laisse pas d'affectation partielle.

**Critères d'acceptation.**

- Le message UI « transmise pour examen » devient vrai.
- Aucun `delete()` d'affectation dans le parcours nominal.
- L'historique répond à « qui, quand, quoi, pourquoi ».
- Tests API + UI verts.

---

### A2 — Référence normative fiable et renumérotation tracée (points 04, 09)

**Objectif.** Rendre la référence normative stable, avec statut provisoire/officiel, journal de renumérotation et alias des anciennes références.

**Modèles / champs.**

- `Norme.reference_status` : `PROVISOIRE`, `OFFICIEL`.
- `Norme.reference_locked_at` (nullable).
- `NormeReferenceHistory` : `norme`, `old_reference`, `new_reference`, `reason`, `actor`, `created_at`, `source`.
- `NormeReferenceAlias` : `norme`, `reference`, `is_active` (pour les citations et liens anciens).
- Lien explicite avec `STGEDCode` : conserver les deux champs, mais afficher la correspondance et empêcher une divergence non justifiée.

**Endpoints.**

- `POST /api/v1/norms/{id}/renumber/` : `new_reference`, `reason`, `status`.
- `GET /api/v1/norms/{id}/reference-history/`.
- Le champ `reference_number` devient immuable après `OFFICIEL` ; toute modification passe par l'action dédiée.
- `STGEDCode` reste le code documentaire ; la référence normative ne doit pas être écrasée par le code ST v3.

**Règles.**

- Format validé (famille, catégorie, CTM, séquence).
- Unicité globale.
- Une référence officielle ne peut être réutilisée.
- Une référence provisoire peut être renumérotée avec motif.
- Les anciennes références restent résolvables via alias.
- Toute renumérotation est journalisée et notifiée aux parties prenantes.

**Migration.**

- Backfill `reference_status` : `OFFICIEL` pour les normes publiées/homologuées, `PROVISOIRE` sinon.
- Créer un enregistrement d'historique initial pour chaque norme existante.

**UI.**

- Badge « Provisoire / Officielle » dans l'éditeur et la fiche norme.
- Action « Renuméroter » réservée aux rôles autorisés.
- Onglet « Historique des références ».

**Tests.**

- Création auto : statut provisoire.
- Passage en officiel : verrouillage.
- Renumérotation : historique, alias, permissions.
- Doublon refusé.
- Ancienne référence toujours résolvable.
- Migration testée sur une base de test avec données.

**Critères d'acceptation.**

- Impossible de modifier une référence officielle sans action dédiée.
- Toute renumérotation est traçable.
- Le circuit ST v3 et le circuit LEGACY partagent la même référence canonique.

---

### A3 — Reprise après correction LEGACY (point 11)

**Objectif.** Formaliser la boucle de correction du circuit historique, comme ST v3 le fait déjà.

**Modifications.**

- Ajouter un motif de rejet exploitable (`rework_reason`) et un statut de reprise (`REWORK_REQUIRED` ou équivalent).
- Endpoint `POST /api/v1/validation/{id}/resubmit/` : contrôle que la norme est en reprise, que l'acteur est autorisé, crée une nouvelle version/ronde et remet le dossier en revue.
- Modèle `LegisticReviewRound` (ou journal) : numéro de ronde, motif, acteur, dates, décision.
- UI : afficher le motif, le bouton « Corriger et resoumettre », l'historique des rondes.

**Tests.**

- Rejet → correction → resoumission → nouvelle revue.
- L'historique du rejet est conservé.
- Un acteur non autorisé ne peut pas resoumettre.
- Une norme non rejetée ne peut pas être resoumise.

**Critères d'acceptation.**

- Le circuit LEGACY a une reprise explicite et testée.
- ST v3 conserve son comportement actuel.

---

### A4 — Identité visuelle et logo (transversal, P1) — RÉALISÉ

**Statut.** Réalisé dans la livraison de branding du 6 décembre 2026 : assets remplacés, icônes régénérées, alt corrigés, manifestes et cache mis à jour.

**Actions réalisées.**

- `templates/static/img/logo-cnetp.png` remplacé par le logo fourni (`/sdcard/Download/logo_CNE_ITP.png`, 600×600 ; SHA-256 `ca5661c1...`).
- Générés : `favicon-16`, `favicon-32`, `apple-touch-icon-180`, `android-chrome-192`, `android-chrome-512`, `logo-cnetp-192`, `logo-cnetp-512`.
- `web/static/dist/manifest.json` et `web/static/dist/app-manifest.json` mis à jour (`?v=20261206-brand-2`).
- `web/static/dist/sw.js` passé à `cnetp-portail-v8`.
- `web/static/dist/img/logo-cnetp.png`, `flutter_app/assets/img/logo-cnetp.png` et les icônes Flutter/Android remplacés.
- Textes alternatifs corrigés dans 22 templates : `alt="Logo CNE-ITP"`.
- `logo-cne-itp-splash.png` conservé : déjà correct.

**Actions restantes.**

- Vérification visuelle des principaux écrans : base, app expert, CTC, pilotage, documents imprimés.
- Vérification des icônes PWA installées et de l'application Flutter.
- Ajouter un test automatique d'empreinte pour empêcher le retour des armoiries RDC.

**Critères d'acceptation.**

- Tous les écrans et supports utilisent le logo CNE-ITP.
- Les textes alternatifs sont corrects.
- Le cache du service worker est incrémenté.
- Le test d'empreinte passe.

---

## 5. Groupe B — Compléter les parcours (P2)

### B1 — « Mon espace » et « Mes normes » (points 03, 12)

**Objectif.** Offrir une vue agrégée du travail de l'expert, au lieu de modules dispersés.

**Endpoints.**

- `GET /api/v1/me/workspace/` : compteurs et éléments récents (tâches, normes, documents, votes, commentaires, notifications, examens en attente).
- `GET /api/v1/norms/my/` : normes où l'utilisateur est affecté, a voté, a commenté ou a déposé un document.
- `GET /api/v1/tasks/my/` : tâches assignées, tous WG confondus.

**UI.**

- Nouvel onglet « Mon espace » dans la SPA expert.
- Bloc « Guide de travail » : étapes recommandées, liens vers les actions.
- Bloc « Mes tâches » : échéances, priorités, statuts.
- Bloc « Mes normes » : dernière activité, statut, prochaine action.
- Bloc « Mes documents », « Mes votes », « Mes notifications ».

**Permissions.**

- Un utilisateur ne voit que ses propres données et celles de son périmètre CTM.
- Les agrégats ne doivent pas fuiter de titres hors périmètre.

**Tests.**

- Isolation entre experts.
- Compteurs exacts.
- États vides.
- Liens profonds vers les modules.
- Un expert hors CTM ne voit pas les normes du CTM.

**Critères d'acceptation.**

- L'expert dispose d'un point d'entrée unique.
- Le guide de travail est visible et actionnable.
- Aucun endpoint ne renvoie de données hors périmètre.

---

### B2 — Codification unifiée et indice de révision (points 04, 06)

**Objectif.** Relier la référence normative, le code documentaire ST v3 et l'indice de révision.

**Modifications.**

- Définir une **référence canonique** par norme.
- `STGEDCode` reste le code documentaire, mais son lien avec la norme est affiché et contrôlé.
- Ajouter `Norme.revision_index` (ex. `A`, `B`, `C`) et `revision_reason`.
- Modèle `NormeRevisionHistory` : index, motif, acteur, date, version liée, acte d'adoption/adaptation.
- Relier les `Amendement` existants (`apps/amendments/models.py:7-56`) à l'indice et au dossier de révision, sans les confondre avec une adoption partielle.
- Interdire la création d'une version sans indice de révision cohérent (ou générer automatiquement).
- Afficher l'indice dans l'éditeur, la fiche, le PDF et l'historique.

**Tests.**

- Création d'une version : indice cohérent.
- Renumérotation : pas de collision avec l'indice.
- Historique des révisions.
- Amendements : version, section, vote et décision reliés à l'indice.
- Codification ST v3 : correspondance visible.
- Migration des normes existantes.

**Critères d'acceptation.**

- Une norme a une référence canonique et un indice de révision.
- Les deux circuits ne divergent plus silencieusement.
- Les tests de version/diff/restauration restent verts.

---

### B3 — Profil CTC complet (point 10)

**Objectif.** Donner à chaque membre CTC une vue unique de son identité, de son rôle et de ses travaux.

**Contenu.**

- Identité et coordonnées (édition limitée aux informations personnelles).
- Pôle, sous-rôle, structure d'origine, mandat ST v3 le cas échéant.
- Habilitations effectives (lecture des capacités calculées côté serveur).
- CTM/SC/WG d'affectation.
- Examens en attente et historique des décisions.
- Activité récente : dossiers traités, actions, notifications.
- Accès aux documents et aux procédures du poste.

**UI.**

- `/ctc/profil/` ou `/mon-profil-ctc/`, accessible aux rôles CTC.
- Lecture seule pour les données de mandat ; édition pour les coordonnées personnelles.

**Tests.**

- Un expert non CTC ne peut pas accéder.
- Un CTC ne voit que ses examens et son périmètre.
- Les habilitations affichées correspondent aux contrôles serveur.
- Les données de mandat ne sont pas modifiables.

**Critères d'acceptation.**

- Le profil CTC est la source de vérité visuelle des habilitations.
- Aucune divergence entre l'UI et les permissions serveur.

---

### B4 — Espace ACGT / veille ISO (point 15)

**Objectif.** Donner à l'ACGT un espace de veille et de traitement des examens ISO, au lieu d'un simple widget.

**Contenu.**

- Tableau de bord ACGT : examens assignés, échéances, normes concernées, indicateurs.
- File des examens ISO : filtres, priorités, statuts.
- Formulaire d'avis : observations, références ISO/SADC, acceptation/refus.
- Historique des décisions et des allers-retours.
- Indicateurs de veille : nombre d'examens, délais, taux d'acceptation.
- Lien vers les normes et les documents.

**Permissions.**

- `veille_acgt` : accès à l'espace et aux examens assignés.
- `veille_sg` : accès selon le même modèle pour le SG-ITP.
- Les autres rôles CTC : lecture selon périmètre, pas d'action.

**Tests.**

- Accès autorisé pour `veille_acgt`.
- Refus pour un autre sous-rôle.
- Accepter/refuser un examen met à jour le statut et le workflow.
- Un examen hors périmètre est invisible.
- Historique conservé.
- **Créer les tests manquants identifiés dans l'audit.**

**Critères d'acceptation.**

- L'ACGT dispose d'un espace dédié.
- Les examens ISO sont traités sans passer par le widget générique.
- Les tests de rôle et de workflow sont présents.

---

### B5 — Simulation en 14 étapes (point 08)

**Objectif.** Passer des 4 scénarios de 3 étapes au parcours métier complet en 14 étapes.

**Actions.**

- Définir avec les métiers les 14 étapes, les livrables et les critères de réussite.
- Mettre à jour `SCENARIOS` dans `seed_simulations.py`.
- Ajouter si nécessaire : score, feedback, déblocage progressif, mode équipe.
- Ajouter des tests de progression et de complétion.

**Tests.**

- 14 étapes présentes et ordonnées.
- Progression, reprise, complétion.
- Isolation des sessions.
- Mode solo et équipe.

**Critères d'acceptation.**

- Un scénario complet contient 14 étapes.
- Le parcours est testé de bout en bout.

---

## 6. Groupe C — Nouveaux modules et décisions (P2/P3)

### C1 — Actes de reprise, abrogation, modification (point 05)

**Objectif.** Modéliser juridiquement les actes qui affectent une norme.

**Modèles.**

- `NormeActe` : `type` (`REPRISE`, `ABROGATION`, `MODIFICATION`), `mode` (`INTEGRALE`, `PARTIELLE`), `source_norme`, `target_norme`, `reference_acte`, `date_acte`, `decision`, `status` (`DRAFT`, `APPROVED`, `PUBLISHED`), `created_by`, `approved_by`.
- `NormeDispositionImpact` : `acte`, `disposition`, `impact` (`CONSERVEE`, `ADAPTEE`, `EXCLUE`, `AJOUTEE`), `justification`.
- Journal d'audit.

**Workflow.**

- Projet d'acte → validation juridique → approbation → publication.
- Application : la norme source est marquée selon l'acte ; les dispositions impactées sont historisées.
- PDF/export de l'acte.

**Tests.**

- Reprise intégrale : la source est clôturée.
- Reprise partielle : seules les dispositions visées sont impactées.
- Abrogation : la norme devient abrogée.
- Permissions juridiques.
- Historique et export.

**Critères d'acceptation.**

- Un acte est traçable et opposable.
- Les dispositions conservées/adaptées/exclues sont explicites.
- Le workflow est validé par le juridique.

---

### C2 — Vente de normes (point 07)

**Objectif.** Créer un module de commercialisation des normes, après décision.

**Modèles.**

- `NormCatalogItem` : norme, prix, devise, TVA, statut.
- `NormPrice` : historique des prix.
- `Cart`, `CartLine`.
- `Order`, `OrderLine`, `Invoice`.
- `NormLicense` / `NormEntitlement` : droit de téléchargement, durée, conditions.
- Lien avec `Paiement` existant ou nouveau prestataire.

**Fonctions.**

- Catalogue public ou réservé.
- Panier et commande.
- Paiement (mobile money, carte, virement) et facture.
- Droit d'accès au PDF/téléchargement.
- Remboursement/annulation.
- Journal comptable.

**Tests.**

- Prix et TVA.
- Commande → paiement → accès.
- Accès refusé sans licence.
- Remboursement.
- Permissions et sécurité (pas d'IDOR).

**Critères d'acceptation.**

- Le parcours d'achat est complet et sécurisé.
- Les droits d'accès sont vérifiés côté serveur.
- La comptabilité est traçable.

---

### C3 — Expert indépendant (point 13)

**Objectif.** Permettre l'enregistrement d'experts sans structure, si la gouvernance l'autorise.

**Options.**

- Option 1 : `Expert.structure` devient nullable + `affiliation_type` (`STRUCTURE`, `INDEPENDANT`, `CONSULTANT`).
- Option 2 : créer une structure virtuelle « Expert indépendant ».
- Option 3 : ne pas ouvrir ce statut et documenter le refus.

**Impacts.**

- Formulaire d'inscription et de profil.
- Quotas, nominations, votes, affectations.
- Reporting et annuaire.
- Règles de conflit d'intérêts.

**Tests.**

- Inscription sans structure (si autorisé).
- Affectation possible.
- Reporting.
- Permissions inchangées.

**Critères d'acceptation.**

- La décision institutionnelle est documentée.
- Le modèle et les écrans reflètent cette décision.
- Aucune régression sur les experts structurés.

---

### C4 — Intégration externe à préciser (point 14)

**Objectif.** Identifier l'intégration attendue et la rendre robuste.

**Actions.**

- Clarifier l'item manuscrit. L'hypothèse prioritaire est une **référence ou synchronisation externe** (ISO ou autre source normative), car `docs/ctc_settings_integrations.md:7-20` indique que la synchronisation ISO automatique est non disponible.
- Inventorier l'existant : LiveKit, Google Drive, Gemini, SMTP, Twilio/WhatsApp.
- Documenter les variables d'environnement et les secrets.
- Ajouter des adaptateurs, des délais d'attente, des reprises et des logs.
- Tester les échecs (provider indisponible, quota, réponse invalide).
- Mettre en place un E2E ou un test d'intégration contractuel.

**Critères d'acceptation.**

- L'intégration visée est nommée et documentée.
- Les secrets ne sont pas dans le dépôt.
- Les erreurs sont observables.
- Un test couvre le chemin nominal et un échec.

---

## 7. Séquencement recommandé

### Vague 1 — Sécuriser (0 à 3 semaines)

1. A0 — corriger les régressions d'habilitation et de périmètre.
2. A4 — logo (réalisé).
3. A1 — affectation + historique.
4. A2 — référence normative.
5. A3 — reprise LEGACY.

**Objectif :** supprimer les risques de gouvernance et d'identité les plus visibles.

### Vague 2 — Compléter les parcours (3 à 6 semaines)

1. B1 — Mon espace / Mes normes.
2. B2 — codification unifiée et indice de révision.
3. B3 — profil CTC.
4. B4 — espace ACGT / ISO.

**Objectif :** rendre les parcours experts et CTC cohérents.

### Vague 3 — Développer les modules décidés (6 à 12 semaines)

1. C1 — actes de reprise/abrogation/modification.
2. C3 — expert indépendant.
3. B5 — simulation 14 étapes.
4. C2 — vente de normes.
5. C4 — intégration externe.

**Objectif :** ouvrir les capacités nouvelles après arbitrages.

---

## 8. Matrice des permissions (cible)

| Action | Expert | Chef SC / CTM | CTC (sous-rôle) | ST v3 | COPIL | Admin |
|---|---|---|---|---|---|---|
| Demander une affectation | Oui | Oui | Oui | Oui | Oui | Oui |
| Approuver une affectation | Non | Oui (périmètre) | Coordonnateur | Selon mandat | Non | Oui |
| Voir l'historique d'affectation | Oui (soi) | Oui (périmètre) | Oui (périmètre) | Oui (périmètre) | Lecture | Oui |
| Renuméroter une norme | Non | Non | Selon rôle | Oui | Non | Oui |
| Créer un acte de reprise | Non | Non | Juridique | Oui | Validation | Oui |
| Traiter un examen ISO | Non | Non | `veille_acgt` / `veille_sg` | Selon mandat | Lecture | Oui |
| Vendre une norme | Non | Non | Non | Non | Non | Oui (module) |
| Accéder au profil CTC | Non | Oui | Oui | Oui | Non | Oui |

> Les noms de rôles et les périmètres doivent être confirmés pour chaque circuit (`LEGACY` vs `ST v3`). Ne pas réutiliser les identifiants de rôle d'un circuit dans l'autre sans table de correspondance.

---

## 9. Tests et qualité

### Avant chaque lot

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Tests ciblés du lot
- Tests de permissions (au moins un test « autorisé » et un test « refusé » par endpoint)
- Tests de migration sur base vide et sur base avec données

### Après chaque lot

- Régressions des modules touchés
- `scripts/run_checks.sh check`, `migcheck`, `test`
- Vérification UI sur les rôles concernés
- Mise à jour de l'audit et du plan

### Tests à créer en priorité

1. A1 : demande sans effet, approbation, refus, permissions, atomicité.
2. A2 : verrouillage, renumérotation, alias, doublons.
3. B4 : accès `veille_acgt`, refus des autres rôles, décision ISO.
4. B1 : isolation « mes normes ».
5. C1 : impacts de dispositions.
6. C2 : accès au téléchargement après achat.

### Limites actuelles de l'environnement

- `mon_env/` corrompu : ne pas l'utiliser.
- `livekit` absent du venv de test : les webhooks ne peuvent pas être testés tels quels.
- Suite complète et E2E non exécutées dans l'audit : à planifier avant la vague 1.

---

## 10. Critères d'acceptation globaux

Une amélioration est considérée comme terminée lorsque :

1. l'interface est accessible au rôle prévu ;
2. le backend applique les règles et les permissions côté serveur ;
3. les données sont historisées et migrées ;
4. les tests unitaires, API et permissions passent ;
5. les régressions des modules touchés passent ;
6. la documentation utilisateur/administrateur est mise à jour ;
7. l'audit est révisé avec le nouveau statut.

---

## 11. Risques du plan

| Risque | Impact | Mitigation |
|---|---|---|
| Décisions 05/07/13/14 non prises | Blocage des lots C | Traiter les P1 d'abord ; documenter les décisions |
| Migration des références existantes | Données historiques cassées | Backfill, alias, tests sur copie |
| Divergence LEGACY / ST v3 | Permissions incohérentes | Matrice dédiée, feature flags, pas de fusion précipitée |
| Logo non autorisé | Identité visuelle erronée | Demander l'autorisation formelle |
| Secrets d'intégration | Fuite ou panne | Variables d'environnement, coffre, audit |
| Manque de tests E2E | Régressions UI | Ajouter Playwright/Flutter avant vagues |
| Environnement de test instable | Faux négatifs | Utiliser `/tmp/opencode/venv`, base en mémoire, scripts robustes |

---

## 12. Prochaines étapes immédiates

1. **Valider cet audit et ce plan** avec la direction technique et la gouvernance.
2. **Trancher les décisions restantes** : approbateur d'affectation, format de référence, doctrine de reprise, vente, expert indépendant, intégration 14. Le logo est déjà corrigé.
3. **Lancer la vague 1** : A0, A1, A2, A3 (A4 réalisé).
4. **Créer les tests manquants** avant toute nouvelle fonctionnalité : ISO/ACGT, « mes normes », profil CTC.
5. **Ne pas committer** `mon_env/`, les secrets, la base de production ni les fichiers d'un autre intervenant.
6. **Réviser l'audit** après chaque lot et mettre à jour les statuts.

---

*Plan produit en lecture seule. Aucun code applicatif modifié, aucun commit ni push effectué.*
