# Anomalies consolidées — décision du directeur

État des preuves : campagne du 23/11/2026 sur e610a29d ; consolidation 25/11. Différentiel jusqu’à5b5f18e7 contrôlé : principaux fichiers cités inchangés. Aucun nouveau résultat dynamique n’est déduit de cette revue. Les priorités conditionnelles et les arbitrages ne sont pas des dysfonctionnements exécutés. AucunP0 démontré.

Gravité : P1 majeur, P2 modéré, P3 mineur. Les observations UI mineures et écarts documentaires sont détaillés dans les transversaux et ne gonflent pas ce registre. Les symptômes redondants sont regroupés.

| ID | Objet | Priorité | Preuve |
|---|---|---|---|
| AC-01 | Coordonnées de contributeurs accessibles anonymement | P1 | TESTÉ |
| AC-02 | Validation légistique par un IT hors rôle, hors phase et pendant gel | P1 | TESTÉ |
| AC-03 | Introduction depuis le tableau de bord sans création des examens | P1 | TESTÉ |
| AC-04 | Transmission possible après remplacement de l’accord FEC par un refus | P1 | TESTÉ |
| AC-05 | Renvoi SC compatible avec une transmission ultérieure | P1 | TESTÉ |
| AC-06 | Sortie persistée avant échec de la transition macro | P1 | TESTÉ |
| AC-07 | Examen ISO attribué à SG alors que seul ACGT peut décider | P1 | TESTÉ |
| AC-08 | Visas méthodologiques modifiables hors phase et statuts ambigus | P1 | TESTÉ |
| AC-09 | Chemin d’assignation analytique vers un lecteur sans décision | P1 | TESTÉ / VISIBLE / CODE |
| AC-10 | Avis économique approuvé sans motivation ni hypothèse renseignée | P2 | TESTÉ |
| AC-11 | Budget statique présenté comme suivi réel et création de ligne sans effet | P1 | TESTÉ / VISIBLE / CODE |
| AC-12 | Écrans Communication et Comptes encore à venir | P2 | VISIBLE / CODE |
| AC-13 | Étape SIG conditionnelle sans clôture applicative retrouvée | P1 conditionnel | CODE / NON TESTÉ |
| AC-14 | Recherche de code GED accessible sans rôle ST | P2 | TESTÉ |
| AC-15 | Versions GED légitimes comptées comme doublons de code | P2 | TESTÉ |
| AC-16 | Périmètre de sauvegarde et volumes privés incomplets pour reprise globale | P1 conditionnel | CODE / NON TESTÉ |
| AC-17 | Vérifications de sauvegarde supprimables en mode Python optimisé | P2 | CODE / NON TESTÉ |
| AC-18 | Preuve historique du mandat et analyses corrigées inégalement conservées | P2 | CODE / NON TESTÉ |
| AC-19 | Contrat PV400 divergent du périmètre de lecture404 | P2 à arbitrer | TESTÉ / CODE |
| AC-20 | Motif de décision facultatif sur mobile, obligatoire sur web | P2 | CODE / NON TESTÉ |
| AC-21 | Création publique acceptée hors phase d’enquête | P1 | TESTÉ |

## AC-01 — Coordonnées de contributeurs accessibles anonymement

- **Rôle concerné** : Enquêtes publiques.
- **Page/module et sources** : `api/v1/public/views.py:25-30,79-121 ; serializers.py:11-43`.
- **Attendu** : Les coordonnées nécessaires au suivi doivent être réservées aux lecteurs autorisés.
- **Observé** : Le détail et pending_review renvoient les coordonnées fictives sans authentification. La liste générale présente aussi le risque CODE, sans nouvelle sonde spécifique.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_public_anonymous_exposes_synthetic_email ; contre_verifications_complement.xml:test_public_pending_review_is_anonymous` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Créer une contribution fictive ; déconnecter le client ; GET détail puis pending_review ; constater email et nom renvoyés.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Séparer les représentations publiques/internes et appliquer une permission explicite à chaque action. Ne pas supprimer la contribution originale.

## AC-02 — Validation légistique par un IT hors rôle, hors phase et pendant gel

- **Rôle concerné** : Juridique, administration.
- **Page/module et sources** : `api/v1/validation/views.py:121-132,270-311`.
- **Attendu** : La décision normative doit respecter rôle, assignation, phase, circuit et gel applicables.
- **Observé** : Un compte fictif IT_ADMIN avec is_ctc_staff valide un examen sans légiste assigné. Une seconde sonde passe pendant le gel avec un processus SIGNED_OUT.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_non_jurist_staff_can_validate_other_legistic ; contre_verifications_complement.xml:test_legistic_validates_during_freeze_outside_phase` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Créer compte IT fictif flagCTC ; examen sans légiste ; POST validate-ctc. Refaire avec gel et étape SIGNED_OUT ; HTTP200 et REVIEW_COMPLETED.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Unifier le contrat serveur de validation avec les habilitations réelles ; conserver les refus et le contrôle croisé de l’espace ST.

## AC-03 — Introduction depuis le tableau de bord sans création des examens

- **Rôle concerné** : Coordonnateurs.
- **Page/module et sources** : `web/ctc_views.py:1480-1494,1554-1575`.
- **Attendu** : Les deux voies d’introduction doivent produire les examens requis du dossier.
- **Observé** : /validation/ passe à MULTI_REVIEW sans ISOReview ni ScheduleReview ; /reception/ initialise les examens. Le défaut apparaît quand ils n’existent pas déjà.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_dashboard_intake_does_not_initialize_reviews` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Dossier fictif RECEPTION reçu/indexé/rapporté, sans examens ; POST validation action validate ; vérifier étape et absence des examens.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Employer un service transactionnel d’introduction unique, idempotent, partagé par les deux voies ; tester aussi les dossiers déjà initialisés.

## AC-04 — Transmission possible après remplacement de l’accord FEC par un refus

- **Rôle concerné** : FEC, coordination.
- **Page/module et sources** : `web/ctc_views.py:1318-1330,1358-1369`.
- **Attendu** : Un refus industriel actuel doit empêcher l’envoi d’un dossier qui exige un avis favorable.
- **Observé** : industrial_completed_at reste renseigné après REJECTED ; la transmission ne relit pas le statut FEC et atteint SIGNED_OUT.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_fec_reject_after_approve_still_transmits` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Consultation INDUSTRIAL fictive ; accepter puis refuser par POST ; le coordonnateur transmet ; vérifier avis REJECTED et processus SIGNED_OUT.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Revalider les décisions courantes sous transaction et définir un réexamen traçable ; invalider les jalons dérivés quand une décision change.

## AC-05 — Renvoi SC compatible avec une transmission ultérieure

- **Rôle concerné** : Coordonnateurs.
- **Page/module et sources** : `web/ctc_views.py:1554-1595,1358-1370`.
- **Attendu** : Un dossier renvoyé doit attendre la reprise explicitement autorisée avant transmission.
- **Observé** : Le renvoi renseigne returned_to_sc_at sans désactiver l’admissibilité d’envoi ; une transmission suivante réussit.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_returned_dossier_can_still_transmit` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Dossier INDUSTRIAL fictif complet ; POST validation return avec motif ; POST transmettre-pilotage ; constater les deux horodatages.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Définir état de retour/reprise et prérequis communs à toutes les transitions ; ne pas effacer le motif ni l’historique.

## AC-06 — Sortie persistée avant échec de la transition macro

- **Rôle concerné** : Coordination, Pilotage.
- **Page/module et sources** : `apps/governance/models.py:894-907 ; web/ctc_views.py:1342-1393`.
- **Attendu** : Une transition refusée doit laisser le dossier dans un état cohérent.
- **Observé** : La sonde avec norme DRAFT et processus INDUSTRIAL admissible reçoit500 ; SIGNED_OUT et signed_out_at sont sauvegardés tandis que le statut macro reste DRAFT.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications_complement.xml:test_partial_transmission_persists_after_macro_failure` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Construire cet état synthétique incohérent sans utiliser de dossier officiel ; désactiver la remontée d’exception du client de test ; transmettre puis relire base et processus.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Valider le contrat avant écriture et rendre la sortie/transition macro atomiques ; détecter et traiter les anciens états divergents sans les corriger silencieusement.

## AC-07 — Examen ISO attribué à SG alors que seul ACGT peut décider

- **Rôle concerné** : Veille ACGT et SG.
- **Page/module et sources** : `web/ctc_views.py:149-195,1248-1275`.
- **Attendu** : Attribuer la décision à un acteur qui possède réellement le droit requis. SG reste consultatif selon le scénario.
- **Observé** : Le premier ISO_EXPERT peut être SG ; il reçoit l’examen mais son POST est refusé403. Le refus est légitime, l’attribution est incohérente.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_iso_assignment_to_sg_cannot_be_decided` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Créer SG comme premier ISO_EXPERT éligible ; initialiser les examens ; vérifier affectataire ; tenter sa décision et constater403.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Sélectionner un décideur éligible par droit confirmé ; signaler poste vacant et prévoir réattribution autorisée ; ne pas ouvrir la décision à SG par simple commodité.

## AC-08 — Visas méthodologiques modifiables hors phase et statuts ambigus

- **Rôle concerné** : Planification, scientifique.
- **Page/module et sources** : `web/ctc_views.py:1170-1243 ; apps/validation/models.py:116-138 ; apps/governance/models.py:874-892`.
- **Attendu** : Les avis qui fondent une complétude doivent rester cohérents avec la phase et la politique de réexamen.
- **Observé** : Planner peut refuser après INDUSTRIAL et scientist après SIGNED_OUT ; le flag all_reviews_completed reste vrai. COMPLETED scientifique est accepté mais ne satisfait pas is_completed.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_methodology_accepts_modification_after_industrial, test_scientist_completed_is_not_completed ; contre_verifications_complement.xml:test_scientific_modification_after_signed_out` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Examen APPROVED et processus avancé ; POST REJECTED depuis le titulaire ; relire flag/étape. Autre cas : POST COMPLETED avec planner APPROVED.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Encadrer phase, statuts et réexamen ; recalculer les jalons actuels. Clarifier Terminé/Approuvé ; corriger aussi la description trop affirmative du Guide D.2 p8.

## AC-09 — Chemin d’assignation analytique vers un lecteur sans décision

- **Rôle concerné** : ACGT et analystes, FEC.
- **Page/module et sources** : `web/ctc_views.py:618-638 ; templates/ctc/app/components/assignations_view.html:81-85 ; dashboard_module.html`.
- **Attendu** : Le titulaire doit retrouver une action de décision autorisée et la relecture de son examen.
- **Observé** : Le clic ACGT Ouvrir le dossier aboutit au lecteur sans bouton Accepter. Les anciens widgets ISO/écologie/économie/méthodologie/FEC ne sont plus inclus. Les autres parcours complets restent à recetter.
- **Niveau de preuve** : **TESTÉ / VISIBLE / CODE**.
- **Preuve conservée** : `ui_focus.json:ACGT ; ui_focus.xml ; CAPTURES/focus_ACGT_lecteur.png ; ui_19_roles.json pour cinq files` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Compte ACGT fictif avec examen PENDING ; ouvrir assignations puis le lien du dossier ; vérifier URL lecture et zéro bouton Accepter dans le scénario.
- **Gravité** : P1.
- **Confiance** : élevé pour le cas ACGT ; moyen pour généralisation.
- **Recommandation** : Raccorder un écran de traitement contrôlé ; tester décision enregistrée et relecture. Ne pas réinclure aveuglément tous les vieux composants ni attribuer des droits supplémentaires.

## AC-10 — Avis économique approuvé sans motivation ni hypothèse renseignée

- **Rôle concerné** : Économiste.
- **Page/module et sources** : `web/ctc_views.py:1279-1287 ; apps/validation/models.py:91-113 ; Guide G09 p34`.
- **Attendu** : Le guide attend un avis motivé avec méthode/sources ; les données chiffrées obligatoires doivent être définies selon le dossier.
- **Observé** : APPROVED est accepté avec comments vide et lifecycle_cost_usd nul. Cela ne prouve pas que tous les dossiers doivent obligatoirement porter le même calcul.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications_complement.xml:test_economic_approves_without_numbers_or_notes` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Créer EconomicReview assigné en MULTI_REVIEW ; POST APPROVED sans feedback ; relire statut, commentaire et coût.
- **Gravité** : P2.
- **Confiance** : élevé sur résultat ; moyen sur complétude exigée.
- **Recommandation** : Définir les prérequis de motivation et d’hypothèses applicables ; raccorder les champs utiles ; ne pas inventer une formule économique officielle.

## AC-11 — Budget statique présenté comme suivi réel et création de ligne sans effet

- **Rôle concerné** : GAF.
- **Page/module et sources** : `templates/ctc/app/components/financial_module.html:12-73,113-122 ; app.html:240-242`.
- **Attendu** : Un état de suivi doit afficher des données réelles ou annoncer explicitement son indisponibilité.
- **Observé** : Dans une base fictive sans écritures, le budget affiche USD47,200, engagé12,850, à liquider3,400. Cliquer Nouvelle ligne ne change ni panneau ni URL ; aucun formulaire ne s’ouvre.
- **Niveau de preuve** : **TESTÉ / VISIBLE / CODE**.
- **Preuve conservée** : `ui_focus.json:ST15 ; CAPTURES/focus_ST15_financial_desktop.png ; ui_focus.xml` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Mandat fictif ST15 ; ouvrir financial ; constater montant littéral ; cliquer Nouvelle ligne et comparer le panneau.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Raccorder les données et actions aux API FINANCE existantes ; retirer ou identifier les valeurs de démonstration. Ne pas confondre ce module actif avec l’ancien grand livre orphelin.

## AC-12 — Écrans Communication et Comptes encore à venir

- **Rôle concerné** : Communication, IT.
- **Page/module et sources** : `templates/ctc/app/app.html:201-214 ; apps/governance/st_spaces.py:178-186`.
- **Attendu** : Les outils annoncés au poste doivent permettre son travail ou indiquer honnêtement leurs limites.
- **Observé** : Communication ST19 et Comptes ST18 affichent un module à venir. Les services dispatch et la console administrative distincte existent : pas absence générale de communication/administration.
- **Niveau de preuve** : **VISIBLE / CODE**.
- **Preuve conservée** : `ui_focus.json:ST18,ST19 ; CAPTURES/focus_ST18_accounts_desktop.png ; focus_ST19_communication_desktop.png` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Mandats fictifs ST18 et ST19 ; ouvrir accounts et communication ; observer le message.
- **Gravité** : P2.
- **Confiance** : élevé.
- **Recommandation** : Prioriser un parcours minimal raccordé aux services existants ; définir le valideur et les habilitations. Classer comme fonction non livrée, pas régression démontrée.

## AC-13 — Étape SIG conditionnelle sans clôture applicative retrouvée

- **Rôle concerné** : SIG BEAU et OVD.
- **Page/module et sources** : `apps/governance/models.py:770-779,857-873 ; web/urls.py ; templates/ctc/composants/serveur_sig.html`.
- **Attendu** : Si requires_sig est activé, un cartographe doit pouvoir remettre un résultat et terminer selon un parcours contrôlé.
- **Observé** : mark_sig_completed existe mais aucun appelant métier retrouvé. Le composant spatial ancien est orphelin. Aucun dossier réel n’a été forcé dans cette étape.
- **Niveau de preuve** : **CODE / NON TESTÉ**.
- **Preuve conservée** : `AUDIT_15_SIG_BEAU.md ; AUDIT_16_SIG_OVD.md ; Guide D.5 et G15/G16` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Sur une instance fictive à préparer : introduire un dossier requires_sig ; rechercher une action serveur de dépôt/clôture. Ce scénario n’a pas été exécuté.
- **Gravité** : P1 conditionnel.
- **Confiance** : élevé sur recherche ; moyen sur impact déployé.
- **Recommandation** : Définir/appuyer le parcours avant activation ; conserver la fiche documentaire de repli prévue par le guide. Droits identiques BEAU/OVD non considérés comme bug.

## AC-14 — Recherche de code GED accessible sans rôle ST

- **Rôle concerné** : GED.
- **Page/module et sources** : `api/v1/st_ged_views.py:361-381 ; api/v1/st_admin_views.py:33-42`.
- **Attendu** : Les recherches de métadonnées internes doivent appliquer le périmètre métier autorisé.
- **Observé** : Un compte authentifié sans rôle ST reçoit norme_id, référence/source et auteur d’un code. La liste GED est refusée403 au même compte.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications_ged.xml:test_code_lookup_non_st_account_reads_private_code ; sondes_ged.py` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Créer code synthétique autorisé ; se connecter avec un compte fictif sans rôle ; GET code-lookup ; comparer GET listeGED.
- **Gravité** : P2.
- **Confiance** : élevé.
- **Recommandation** : Appliquer actor et contrôle de périmètre aux recherches ; limiter les champs renvoyés. Pas de téléchargement de pièce privée démontré dans cette sonde.

## AC-15 — Versions GED légitimes comptées comme doublons de code

- **Rôle concerné** : GED et chef documentaire.
- **Page/module et sources** : `apps/governance/st_ged.py:627-646`.
- **Attendu** : Trois versions d’un dossier sous un code autorisé ne doivent pas signifier trois dossiers utilisant un code interdit.
- **Observé** : Le calcul nb_indexations moins nb_codes distincts retourne2 doublons et reference_unique=False pour trois versions successives licites.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications_ged.xml:test_three_legal_versions_are_counted_as_duplicate_codes` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Indexer trois versions du même dossier et même code ; GET synthèse GED ; lire statistics.conformity.
- **Gravité** : P2.
- **Confiance** : élevé.
- **Recommandation** : Calculer la réutilisation entre dossiers et présenter séparément le nombre de versions ; conserver les versions et décisions historiques.

## AC-16 — Périmètre de sauvegarde et volumes privés incomplets pour reprise globale

- **Rôle concerné** : IT.
- **Page/module et sources** : `apps/governance/phoenix_backup.py:53-64 ; apps/reporting/models.py:13 ; advisory_models.py:14-21 ; docker-compose.yml:43-45`.
- **Attendu** : Une reprise globale doit inclure toutes les racines de fichiers effectivement utilisées et leur persistance.
- **Observé** : La base entière est copiée, mais seules media et .phoenix_documents sont archivées. Rapports/avis privés utilisent d’autres racines. Le compose ne déclare pas de volumes pour toutes ces pièces.
- **Niveau de preuve** : **CODE / NON TESTÉ**.
- **Preuve conservée** : `AUDIT_18_IT_BTC.md:§4,§6 ; aucune perte de production démontrée` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Scénario à préparer : fichiers fictifs dans chaque stockage, backup et restauration isolée, puis recréation de conteneur de test. Non exécuté dans cet audit.
- **Gravité** : P1 conditionnel.
- **Confiance** : élevé sur configuration ; moyen sur impact réel.
- **Recommandation** : Inventorier les stockages, les archiver et vérifier la reprise/persistance en cible ; ne pas dire que seules16tables sont sauvegardées : c’est le manifeste qui est limité.

## AC-17 — Vérifications de sauvegarde supprimables en mode Python optimisé

- **Rôle concerné** : IT.
- **Page/module et sources** : `apps/governance/phoenix_backup.py:69-79 ; web/ctc_settings_views.py:74-79`.
- **Attendu** : Les contrôles d’intégrité annoncés doivent être exécutés dans tout mode supporté et leurs échecs tracés.
- **Observé** : Des assert assurent les contrôles critiques et disparaissent avec -O. Succès restore_verified et message ne précisent pas le périmètre limité de restitution.
- **Niveau de preuve** : **CODE / NON TESTÉ**.
- **Preuve conservée** : `AUDIT_18_IT_BTC.md ; Guide D.7 p9` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Inspecter les assertions ; essai -O sur copie synthétique à réaliser, jamais sur production.
- **Gravité** : P2.
- **Confiance** : élevé sur code ; mode déployé inconnu.
- **Recommandation** : Utiliser contrôles explicites, journal d’échec et preuve de reprise complète distincte ; prévoir rétention. Aucune fuite publique déduite des copies sous parent0700.

## AC-18 — Preuve historique du mandat et analyses corrigées inégalement conservées

- **Rôle concerné** : Coordination, juridique, IT.
- **Page/module et sources** : `apps/core/ctc_audit.py:57-85 ; web/ctc_settings_views.py:26-33 ; apps/governance/st_legal.py:95-125`.
- **Attendu** : Retrouver l’habilitation d’un acte sensible et l’analyse soumise avant son retour.
- **Observé** : JournalMigration est bien alimenté et contrôlable ; en revanche certaines actions CTC n’ont pas le mandat figé, Settings n’alimente pas le scope croisé et un avis juridique RETURNED réutilise/remplace son analyse.
- **Niveau de preuve** : **CODE / NON TESTÉ**.
- **Preuve conservée** : `TRACABILITE_REPORTING.md:TE01..04 ; tests existants test_st_legal.py:88-99` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Sondes à préparer : changement ultérieur de mandat et relecture ; correction d’un avis retourné et recherche de l’ancien texte. Pas d’absence globale d’audit affirmée.
- **Gravité** : P2.
- **Confiance** : élevé sur champs ; moyen sur couverture entière.
- **Recommandation** : Uniformiser la preuve d’acte et conserver un snapshot avant correction ; ne pas réattribuer rétroactivement l’habilitation aux anciens actes.

## AC-19 — Contrat PV400 divergent du périmètre de lecture404

- **Rôle concerné** : Assistant et coordination.
- **Page/module et sources** : `tests/test_post6_administration.py:136-152 ; api/v1/meetings/views.py:64-85,774-840`.
- **Attendu** : Définir si le mandat coordination seul donne accès aux réunions/PV CTC hors participation.
- **Observé** : Le test attend400 pour un PV administratif non signable mais reçoit404 : le queryset retire d’abord le coordonnateur non participant. Aucune signature abusive n’est démontrée.
- **Niveau de preuve** : **TESTÉ / CODE**.
- **Preuve conservée** : `suite_ciblee.xml:test_pv_versions_freeze_on_submission_no_auto_approval` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Exécuter le test nommé sur base fictive ; comparer le filtrage participant puis périmètreST avant sign.get_object.
- **Gravité** : P2 à arbitrer.
- **Confiance** : élevé sur résultat ; règle à confirmer.
- **Recommandation** : Arbitrer le contrat de lecture puis adapter service ou test ; ne pas ajouter un flag global pour faire passer le test.

## AC-20 — Motif de décision facultatif sur mobile, obligatoire sur web

- **Rôle concerné** : Assistant exécutif.
- **Page/module et sources** : `api/v1/mobile/ctc_views.py:339-362 ; web/ctc_views.py:1134-1135`.
- **Attendu** : Contrat de motivation cohérent pour la même décision de demande opérationnelle.
- **Observé** : Le mobile accepte un commentaire vide, le web exige un motif. Le middleware peut néanmoins tracer l’acte mobile : pas absence générale d’audit.
- **Niveau de preuve** : **CODE / NON TESTÉ**.
- **Preuve conservée** : `AUDIT_03_ASSISTANT_EXECUTIF.md ; suite_ciblee ne cible pas ce cas vide explicitement` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Comparaison des deux vues ; sonde dédiée POST vide web/mobile à exécuter sur instance fictive.
- **Gravité** : P2.
- **Confiance** : élevé sur code.
- **Recommandation** : Aligner la validation du motif sans transformer approbation de demande en attribution automatique d’un droit.

## AC-21 — Création publique acceptée hors phase d’enquête

- **Rôle concerné** : Enquêtes publiques.
- **Page/module et sources** : `api/v1/public/views.py:25-30,54-77 ; api/v1/public/serializers.py:18-26`.
- **Attendu** : Toute voie de soumission doit contrôler la phase d’enquête et les prérequis applicables.
- **Observé** : L’action spécialisée submit_for_norm vérifie PUBLIC_INQUIRY, mais create standard accepte une norme DRAFT.
- **Niveau de preuve** : **TESTÉ**.
- **Preuve conservée** : `contre_verifications.log:test_public_standard_create_accepts_draft` ; logs/XML dans `06_PREUVES/RESULTATS_TESTS/`, captures dans `06_PREUVES/CAPTURES/` et rapports dans leur dossier dédié.
- **Reproduction** : Sans authentification, POST public-amendments avec norme fictive DRAFT et contenu fictif ; HTTP201 et contribution enregistrée.
- **Gravité** : P1.
- **Confiance** : élevé.
- **Recommandation** : Appliquer le même service de validation à toutes les voies de création, puis traiter séparément les fenêtres/version d’enquête à définir.
