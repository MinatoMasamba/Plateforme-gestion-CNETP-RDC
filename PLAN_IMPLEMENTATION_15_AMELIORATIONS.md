# Plan d’implémentation des 15 améliorations CNE-ITP

## Règles de pilotage

Ce plan est dérivé de l’audit de `main` sur la fenêtre `e28cb9d3..581276c9`. Il ne modifie aucune règle institutionnelle, aucun droit de diffusion et aucun système financier. Une tâche du Groupe C n’est lançable qu’après validation du besoin, de l’autorité décisionnelle et de son périmètre.

**Ordre de livraison :** A puis dépendances communes, puis B, puis C. Les rôles LEGACY, ST v3 et partagés doivent rester distincts.

## Groupe A — Correction de l’existant

### A1. Stabiliser l’actualisation du profil et le choix d’affectation

- **Module :** `web/expert_organisation_views.py`, `web/forms.py`, modèles `experts`/`governance`.
- **Contexte :** le scénario doit créer un choix de groupe, mais retourne actuellement 400.
- **Dépendances :** version d’organisation, formulaire, `ChoixOrganisationExpert`, affectation LEGACY/SC Phoenix.
- **Permissions :** expert authentifié sur son propre profil; validation administrative distincte; aucune auto-activation.
- **Tests prévus :** formulaire valide/invalide, SC-GT incompatibles, mise à jour atomique, double soumission, expert suspendu.
- **Critères d’acceptation :** `test_expert_can_classify_existing_group` passe; aucun champ profil n’est enregistré si le choix est invalide; le choix est daté, soumis pour revue et visible à son auteur.

### A2. Fixer l’isolation inter-version de l’organisation

- **Module :** `apps/governance/phoenix_runtime.py`, `web/phoenix_views.py`, `api/v2/organisation.py`.
- **Dépendances :** statuts de version, activation, choix explicite de version.
- **Permissions :** président/permission de gestion uniquement dans la version autorisée; 404 inter-version; suspension immédiate des droits.
- **Tests prévus :** version plus récente mais non activée, version active, version suspendue, organes hors version, API et web.
- **Critères :** le test inter-version échouant passe; aucune nouvelle version proposée ne remplace silencieusement l’édition active; toute vue/API utilise la même règle.

### A3. Restaurer une supervision CTM filtrée ou retirer clairement les routes anciennes

- **Module :** `web/pilotage_views.py`, `web/supervision_views.py`, templates et services de supervision.
- **Dépendances :** A2 pour le périmètre de version; modèles d’audit CTM.
- **Permissions :** pilotage global/autorité CTM; aucun expert sans mandat.
- **Tests prévus :** accès par CTM, journal filtré, absence de fuite entre CTM, rôle partenaire interdit, redirection documentée si route LEGACY retirée.
- **Critères :** `test_ctm_graphs_and_journal_are_scoped` passe, ou le test/route est remplacé après décision explicite; aucun compteur ni document d’un autre CTM.

### A4. Superviser les échecs de notifications

- **Module :** `apps/norms/notifications.py`, `apps/mobileapp/tasks.py`, observabilité/administration.
- **Dépendances :** journal des événements et files/tâches existantes.
- **Permissions :** consultation réservée support/IT et CTC habilité; données destinataire minimisées.
- **Tests prévus :** succès, erreur fournisseur, destinataires vides, désactivation, absence d’impact transactionnel sur la norme, alerte/traces.
- **Critères :** une notification échouée est observable et rejouable sans dupliquer la modification normatif.

### A5. Sécuriser l’identité visuelle

- **Module :** actifs `templates/static/img`, composants Django et Flutter.
- **Dépendances :** logo officiel validé par l’institution; dimensions originales et variantes autorisées.
- **Permissions :** publication IT après approbation communication; aucune altération par un expert.
- **Tests prévus :** rendu desktop/mobile, accessibilité alt, absence de rognage, poids/compression, Flutter et web sur même actif approuvé.
- **Critères :** proportions intactes, lisibilité mesurée, aucun `cover` destructif; variante splash officiellement validée.

## Groupe B — Achèvement des fonctionnalités partielles

### B1. Transfert et historique unifiés des affectations (01, 02)

- **Module :** `apps/governance`, API v1/v2, espace expert, console pilote/CTC.
- **Dépendances :** A1, A2, définition de l’autorité d’approbation, règles sur documents/travaux en cours.
- **Permissions :** expert initie sa demande; président/autorité habilitée instruit; approbateur distinct; CTC/pilotage consulte selon mandat.
- **Tests :** même SC ou GT, SC/GT incompatibles, affectation expirante, refus/motif, approbation, annulation, transfert avec dossiers/votes, migration LEGACY/ST v3, rollback non destructif.
- **Critères :** ancienne/nouvelle SC et GT, date, motif, demandeur, auteur, approbateur et décision sont conservés; aucune affectation précédente supprimée; effets sur travaux explicitement appliqués; écran expert et décideur accessibles.

### B2. Espace de travail expert complet (03, 12)

- **Module :** `apps/experts`, `apps/norms`, `apps/meetings`, `apps/governance`, web et Flutter.
- **Dépendances :** B1, notifications, GED, versions et mandats.
- **Permissions :** périmètre SC/GT/mandat côté serveur; visibilité différente pour auteur, contributeur, évaluateur, CTC et observateur.
- **Tests :** « mes tâches », document lié, création/version, commentaire structuré, retour CTC, contribution, import, validation, notifications, échéance, filtre mobile.
- **Critères :** l’expert sait quoi faire, comment le faire, dans quel dossier/étape, avec qui, quelle échéance et quel prochain statut; son portefeuille distingue création, rédaction, contribution, import et validation.

### B3. Codification canonique et historique de référence (04, 09)

- **Module :** `apps/norms`, `apps/governance`, services/API CTC, formulaires.
- **Dépendances :** nomenclature institutionnelle, tomes, SC, GT, autorité nommée, A2.
- **Permissions :** CTC habilitée attribue/confirme; création par expert produit au plus un code provisoire; modification de référence protégée.
- **Tests :** concurrence, doublon exact/normalisé, SC/tome/GT, code provisoire→officiel, indice, migration, lien dossier d’origine, audit avant/après.
- **Critères :** réservation atomique; un seul code officiel; historique complet; aucun identifiant de dossier perdu; contrôle métier transversal LEGACY/Phoenix.

### B4. Révisions, annexes et adaptations (06)

- **Module :** `apps/norms`, `apps/amendments`, `documents`, comparaison et exports.
- **Dépendances :** clarification du point manuscrit, modèle de source, B3.
- **Permissions :** expert propose; CTC examine; approbateur désigné publie; lecteurs selon version/adoptée.
- **Tests :** indice, annexe ajoutée/supprimée, source externe référencée, adaptation clause par clause, comparaison, vote, publication, immuabilité des anciennes versions.
- **Critères :** source, adaptation, annexes, auteur, décision et version sont reliés; une comparaison rend visibles conservé/adapté/exclu.

### B5. Simulateur du circuit complet (08)

- **Module :** `apps/simulation`, scénarios, fixtures, tests.
- **Dépendances :** contrats métier validés pour inscription, affectation, norme, réunion, CTC, pilotage.
- **Permissions :** participant/facilitateur; aucun rôle simulateur ne peut écrire dans les modèles officiels.
- **Tests :** chaque scénario demandé, base isolée, vérification d’invariance des normes/affectations/transactions officielles, reset, reprise, score/feedback.
- **Critères :** les 14 étapes du besoin sont simulées dans un environnement métier fictif; aucun objet officiel ne change; un compte formateur peut évaluer les actions.

### B6. Gestion normalisée des blocages CTC (11)

- **Module :** workflow Phoenix, `CTCProcessus` LEGACY, notifications, supervision.
- **Dépendances :** A2/A3, catalogue des causes et responsables, rattachement des pièces.
- **Permissions :** auteur du dossier dépose; examinateur décide dans sa transition; arbitre habilité lève le blocage; observation en lecture seule.
- **Tests :** pièce absente, refus, examen en attente, erreur de version, demande de correction, retour SC, reprise, arbitrage, absence de perte.
- **Critères :** tout blocage a cause, responsable, échéance, action corrective et événement; la correction permet de reprendre sans supprimer versions/décisions.

### B7. Profils expert et CTC cohérents (10)

- **Module :** `apps/experts`, web, Flutter, CTC.
- **Dépendances :** A1, B1, modèle d’habilitation distinct du profil personnel.
- **Permissions :** profil personnel modifiable par l’intéressé; documents sensibles CTC selon besoin; mandat institutionnel géré séparément.
- **Tests :** CV, structure, spécialisations, mandats, SC/GT, activités, historique, notification, confidentialité, mobile/web.
- **Critères :** l’utilisateur distingue profil personnel, workspace et habilitations; aucune donnée sensible accessible à un autre profil; tests web/API/Flutter passent.

### B8. Fonctionnaliser les responsabilités ACGT et la veille (15)

- **Module :** ST v3, gouvernance, examens, veille, documents.
- **Dépendances :** validation institutionnelle des rôles ACGT, matrice de permissions, B2/B6.
- **Permissions :** mandat ACGT explicite avec actions et période; examen ISO indépendant; validation finale selon circuit.
- **Tests :** experts ACGT provenant d’une structure, veille, documents, contribution, examen ISO, non-approbation hors mandat, liens interstructures.
- **Critères :** tout droit correspond à une décision institutionnelle; les capacités sont distinctes des simples libellés/références.

### B9. État des références externes (14)

- **Module :** configuration CTC, connecteurs documentaires, veille normative.
- **Dépendances :** identification lisible de l’outil, licence ISO, contrat/API, propriétaire du secret, politique de cache.
- **Permissions :** activation IT/CTC; secrets non exposés; résultats consultés selon accès au dossier.
- **Tests :** source indisponible, licence expirée, certificat/secret, déduplication, version et date de synchronisation.
- **Critères :** le nom et le fournisseur sont documentés; chaque import a provenance, licence, date et responsable; aucune donnée non autorisée n’est copiée.

## Groupe C — Nouvelles fonctionnalités nécessitant approbation

### C1. Adoption intégrale et partielle (05)

- **Module :** nouveau sous-module d’adoption rattaché à `norms`/`validation`.
- **Dépendances :** procédure institutionnelle, clauses conservées/adaptées/exclues, droits du texte source, autorités signataires.
- **Permissions :** expert propose; CTC instruit; autorités prévues approuvent; public seulement après publication.
- **Tests :** intégrale sans adaptation; partielle avec exclusion, adaptation et annexe; pièce manquante; conflit de droits; révision de l’adoption.
- **Critères :** l’adoption n’est jamais confondue avec une norme nouvelle; chaque clause a un état, une source et une décision traçable.

### C2. Vente et distribution des normes (07)

- **Module :** nouveau module produit/commande/paiement/entitlement; ne pas réutiliser aveuglément `payments` ou App Store.
- **Dépendances :** tarification, droits de diffusion, fiscalité, comptabilité, prestataire de paiement, CGU, facturation et remboursement.
- **Permissions :** catalogue public filtré; administration commerciale distincte; comptabilité vérifie; serveur octroie/revoque l’accès.
- **Tests :** prix, taxe, paiement réussi/échoué/dupliqué, webhook signé, idempotence, reçu, facture, remboursement, téléchargement autorisé/révoqué, audit.
- **Critères :** aucun PDF n’est livré avant autorisation serveur; chaque téléchargement est lié à une transaction validée; preuve et rapprochement comptable disponibles; aucune vente réelle avant feu vert.

### C3. Experts indépendants et accrédités (13)

- **Module :** `apps/experts`, structure/qualification, demandes d’accès et mandats.
- **Dépendances :** définition juridique et institutionnelle, documents admissibles, validité/renouvellement/révocation.
- **Permissions :** candidat demande; service compétent instruit; autorité accrédite; droits restent séparés de l’accréditation.
- **Tests :** structure nulle autorisée ou non selon décision, preuve expirée, renouvellement, suspension, révocation, espace restreint, contributions contrôlées.
- **Critères :** indépendante/accréditée/rattachée sont des états explicitement définis, historiques et non confondus; décision, auteur et portée sont auditables.

## Portes de validation globale

1. **Serveur avant HTML :** aucun menu ne suffit; chaque action est refusée côté API/vue.
2. **Circuit explicite :** chaque test fixe LEGACY, ST v3/Phoenix ou partagé; aucune équivalence implicite d’ID.
3. **Audit complet :** qui, quoi, avant/après, quand, pourquoi, approbateur, circuit et mandat.
4. **Non-régression :** 30 tests des quatre commits restent verts; les trois échecs du lot élargi sont corrigés; tests des fonctionnalités anciennes ciblées restent passants.
5. **Données isolées :** toute recette d’écriture utilise une base de test fraîche, médias `/tmp`, fournisseurs externes neutralisés; aucune vente ou transfert officiel.
