# Rapport général d’audit CNE-ITP — mission supervisée Codex

**Verdict : Partiellement exploitable pour le périmètre étudié.** Des opérations ciblées sont vérifiées, en particulier la réception, le versionnage GED, la confirmation documentaire et l’introduction. Des défauts reproduits de confidentialité, de décision et de transition empêchent de déclarer la chaîne CTC globalement prête.

Campagne d’investigation et essais : **23 novembre 2026**, révision **e610a29d**. Consolidation personnelle du directeur : **25 novembre 2026**. Révision présente lors de cette reprise : **5b5f18e7**. Trois commits de réunions ont été relus en différentiel ; les principaux fichiers portant les anomalies CTC/GED/enquêtes/validation/sauvegarde sont inchangés. Les parcours de réunion ajoutés ne sont pas nouvellement recettés par cet audit.

**Auteur et responsabilité** : directeur Codex, après19 missions spécialisées réellement déléguées et six missions transversales. Maximum trois sous-agents simultanés, en plus du directeur. Les exécutions dynamiques ont été centralisées par ce dernier ; elles ne sont pas attribuées artificiellement aux spécialistes. [Registre des missions](00_ORGANISATION/REGISTRE_MISSIONS.md).

**Destination indépendante** : `audit_cne_itp_supervise_codex_20261123/`. L’utilisateur a confirmé qu’une autre session écrivait dans `audit_cne_itp_multiagents/` et a demandé un dossier propre à cette mission. Les copies et verdicts de cette autre session ne sont pas revendiqués comme travaux de notre équipe.

## A. Synthèse exécutive

La plateforme comporte un socle réel : mandats et habilitations Phoenix, services ST avec révisions, pièces privées, réception contrôlée, versions GED, double contrôle juridique, rapports et journalisation. Leur présence et plusieurs contrats exécutés invalident les conclusions générales « tout est statique », « aucune réserve juridique », « audit vide » ou « anciennes notes perdues ».

La disponibilité professionnelle reste toutefois inégale. Les sondes ont reproduit des coordonnées fictives accessibles anonymement, une soumission hors enquête, une validation légistique par un IT doté du flagCTC, une entrée sans examens et des sorties qui restent possibles après refus ou renvoi. Un échec de transition macro peut laisser la sortie déjà enregistrée. Les visas méthodologiques peuvent évoluer hors phase sans annuler la complétude mémorisée.

Le navigateur confirme aussi un budget littéral présenté comme suivi réel dans une base fictive sans écritures, avec une commande Nouvelle ligne sans effet visible. L’assignation ISO ouvre un lecteur sans commande de décision dans le scénario recetté. Les anciens widgets non inclus ne sont pas assimilés à des écrans visibles.

Le dossier retient **21 familles consolidées**, en séparant les défauts reproduits, les constats CODE conditionnels, les fonctions non livrées et les arbitrages. AucunP0 n’est démontré ; cette absence de constat ne certifie pas la production. Les priorités sont la confidentialité et l’autorisation des décisions, puis la cohérence du circuit et le raccordement des gestes métier.

## B. Couverture réelle de l’audit

### Équipe, code et interfaces

| Indicateur | Couverture réellement obtenue |
|---|---|
| Rôles historiques étudiés |19/19, avec rapport indépendant et revue du directeur |
| Contrôles transversaux |6/6 : parcours, permissions, UI/UX, qualité, traçabilité, conformité institutionnelle |
| Profils historiques ouverts au navigateur |19/19 sur comptes fictifs ; accueil desktop1440×1000 et mobile390×844 |
| Focus ST v3 |Sept postes : ST01,06,11,13,15,18,19 ; huit navigations ciblées en incluant un second cas ACGT |
| Thème sombre |Bascule exécutée sur les sept vues ST ciblées ; captures sombre et mobile, pas tous les rôles/toutes les fonctions |
| Gestes UI ciblés |Clic ACGT assignation→lecteur, zéro bouton Accepter dans ce scénario ; clic GAF Nouvelle ligne sans changement visible |
| Résultats d’affichage |Pas d’erreurJS ni débordement horizontal détecté sur les19accueils et les focus ; aucune conformité complète d’accessibilité déduite |
| Captures conservées |67 PNG, comptes et dossiers fictifs ; manifeste et résultats dans le dossier de preuves |
| Parcours institutionnel intégral |**Zéro** dossier exécuté depuis la création expert jusqu’au JO ; aucune prétention de recette intégrale |

Les surfaces examinées sont cartographiées dans [CARTOGRAPHIE_PROJET](00_ORGANISATION/CARTOGRAPHIE_PROJET.md). Les APIv1, ST, CTC, Pilotage et Phoenix, la navigation web et les composants Flutter pertinents ont été distingués ; aucun build ou test de parité Flutter n’est revendiqué.

### Exécutions et résultat des tests

| Campagne conservée | Résultat | Interprétation |
|---|---|---|
| Suite ciblée ST/CTC/réception/GED/juridique/sauvegarde |139 réussites,1 échec sur140 |Nombreux contrats réels ; échecPV404/400 à expliquer, pas signature abusive |
| Suite transversale Phoenix/paiements/dispatch/reporting |55 réussites,3 échecs sur58 ;1 test désélectionné hors total |Trois échecs liés au harnais, pas défauts de production démontrés |
| Sondes initiales API/services |10 réussites |Neuf comportements problématiques et un segment nominal versionné ; assertions du comportement observé |
| Sondes complémentaires |5 réussites |Confidentialité/gardes/états incohérents reproduits |
| Sondes GED |2 réussites |Recherche de code sans rôle et faux doublons entre versions |
| Dossier pédagogique distinct |1 réussite |Trois sources de contenu différentes, registre et PV en deux fichiers VOTE génériques, confirmation et introduction |
| Deux campagnes navigateur |2 tests réussis |Campagne19profils et focus8vues ; ne pas les compter comme27workflows métier achevés |
| **Total des campagnes achevées** |**218 cas exécutés :214 réussites,4 échecs** |Résultat technique, **pas taux de conformité** ; un test de sonde peut réussir parce qu’un défaut existe |

Les premières tentatives interrompues et les erreurs de préparation du navigateur sont exclues de ce total. Les captures de connexion provenant des tentatives invalides ont été remplacées par la campagne achevée, qui impose HTTP200 et URL `/ctc/`. Les noms d’hôtes inutiles ont été retirés des XML. [Guide des preuves](06_PREUVES/README_PREUVES.md).

Les trois échecs transversaux sont identifiés : le seed de modèle `activity` dépend d’une migration de données non rejouée avec `--nomigrations` ; deux tests de communiqué cherchent des ressources sous un BASE_DIR temporaire qui ne les contient pas. Ils nécessitent une préparation de harnais adaptée, sans réactiver de destinataires réels. L’échecPV vient du filtrage de lecture avant le refus métier400 ; son contrat doit être arbitré. [Analyse technique](05_AUDITS_TRANSVERSAUX/QUALITE_TECHNIQUE.md).

### Dossier pédagogique et limites

Un second essai a confirmé **trois contenus de source distincts**, avec trois empreintes différentes, trois versions numérotées et conservation des deux noms de fichiers `registre_vote.pdf` et `pv_sc.pdf`. Tous deux utilisent le type génériqueVOTE ; le pourcentage est saisi, pas calculé à partir du document. Le typeANNEXE est refusé. Le chef confirme la dernière version, puis le coordonnateur introduit le dossier qui atteint MULTI_REVIEW. Cela ne certifie ni le voteSC applicatif, ni un PV_SC structuré, ni les annexes/bordereaux, ni le parcours complet amont et aval.

Restent **NON TESTÉ** : chaîne expert→contributions→vote/PVSC→CTC→Pilotage→adoption→homologation→publication, clôtureSIG applicative, reprise complète de tous les stockages/services, PostgreSQL et concurrence/charge, déploiement/persistance de production, délivrabilité externe/lecture réelle, accessibilité exhaustive et parité/hors-ligne Flutter. Ces sept familles de vérifications non couvertes interdisent un verdict de disponibilité globale.

### Base locale et migrations

Avant l’audit, une sauvegarde SQLite cohérente a été créée avec contrôle d’intégrité, puis **six migrations** ont été appliquées sur instruction explicite de l’utilisateur : meetings0007/0008, mobileapp0005/0006, norms0014/0015. Le contrôle `migrate --check` a réussi après application, puis à la reprise du 25/11. Aucun autre changement de schéma ni correctif applicatif n’a été effectué pour l’audit. [Preuve d’application](06_PREUVES/LOGS_SANITISES/MIGRATIONS.md).

Les agrégats de la base locale ont été lus en mode lecture seule :8 CTM/38 WG historiques,35normes LEGACY et cinq dossiersRECEPTION. Les20mandats marquésACTIVE et les SC par statut ne suffisent pas à conclure à des droits utilisables : politiqueST, version, dates et habilitations doivent être prises ensemble. Ces données datent du 23/11 et ne sont pas présentées comme état de production ou nouveau relevé du 25/11.

## C. Bilan par pôle historique

| Pôle | Capacités vérifiées / présentes | Réserves déterminantes |
|---|---|---|
| Direction des opérations |Réception administrative et plusieurs contrôles/retours ; supervision, introduction et transmission serveur |Deux voies d’entrée divergentes ; renvoi/transmission et atomicité incorrects ; finale/arbitrage incomplets |
| Analyse et ingénierie documentaire |Examens assignés ; visas séparés ; espace juridiqueST réellement outillé et contrôlé |Ancienne validation légistique trop permissive ; attributionISO ; gardes de phase/statuts ; interfaces décisionnelles non raccordées |
| Logistique, communication et relations extérieures |Services finance/paiements/reporting/dispatch existants ; avisFEC serveur |Finance affichée statique ; enquête publique non cloisonnée et création hors phase ; refusFEC incompatible avec l’envoi mais non bloquant ; communication/usagers à venir |
| Appui technique et numérique |CœurGED, contrôle de fichiers, versionnage/confirmation ; copieSQLite et paramètres techniques réels |Recherche/statistiquesGED ; SIG sans clôture retrouvée ; reprise globale et persistance privée non qualifiées ; comptes/incidents à venir |

Ces pôles sont ceux des19missions historiques. Ils ne remplacent pas les quatre pôlesST v3 plus coordination ni les cinq pôles du cataloguePhoenix.

## D. Matrice des fonctionnalités par rôle

| Poste / profil | Fonction attendue | Disponible | Testée | Problème | Priorité |
|---|---|---|---|---|---|
| [01 — Coordonnateur principal](01_DIRECTION_OPERATIONS/AUDIT_01_COORDONNATEUR_PRINCIPAL.md) / `coordonnateur_principal` | Introduction, supervision, renvoi, transmission | Services présents ; arbitrage/finale incomplets | API transitions et accueil ; pas chaîne intégrale | AC-03 à09 | P1 |
| [02 — Coordonnateur adjoint](01_DIRECTION_OPERATIONS/AUDIT_02_COORDONNATEUR_ADJOINT.md) / `coordonnateur_adjoint` | Continuité de coordination selon mandat | Capacités réelles communes au principal | Contextes ST02..05 et accueil ; suppléance conditionnelle non définie | AC-03 à06,18 | P1 |
| [03 — Assistant exécutif](01_DIRECTION_OPERATIONS/AUDIT_03_ASSISTANT_EXECUTIF.md) / `assistant_executif` | Réception contrôlée et demandes | Réception réelle ; motif mobile divergent | Réception/contrôles négatifs/retours ; accueil et écranST06 | AC-19,20 ; pièces à préciser | P2 |
| [04 — Veille ACGT](02_ANALYSE_DOCUMENTAIRE/AUDIT_04_VEILLE_ACGT.md) / `veille_acgt` | Décision ISO et harmonisation | Serveur présent ; chemin décisionnel incomplet | AttributionSG403 ; clic ACGT→lecteur sans décision | AC-07,09 | P1 |
| [05 — Veille SG-ITP](02_ANALYSE_DOCUMENTAIRE/AUDIT_05_VEILLE_SG.md) / `veille_sg` | Consultation et note comparative | Lecture ; remise consultative non recettée | Accueil/file ; refus décision403 légitime | AC-07 ; note à arbitrer | P1 |
| [06 — Expert juridique](02_ANALYSE_DOCUMENTAIRE/AUDIT_06_JURIDIQUE.md) / `expert_juridique` | Avis ST et examen normatif distincts | ST outillé ; ancienne API trop large | Contrôle croisé/retour ST et validation IT abusive ; écranST13 | AC-02,18 | P1 |
| [07 — Expert environnemental](02_ANALYSE_DOCUMENTAIRE/AUDIT_07_ENVIRONNEMENT.md) / `sauvegardes_ci` | Avis motivé et matrice | Décision serveur ; matrice non raccordée | Accueil ; geste décisionnel intégral non testé | AC-09 ; motivation à préciser | P1 |
| [08 — Planification](02_ANALYSE_DOCUMENTAIRE/AUDIT_08_PLANIFICATION.md) / `planification_recons` | Chronogramme et validation séparée | Notes/statut ; jalons non raccordés au review | Modification après INDUSTRIAL reproduite ; accueil/file | AC-08,09 | P1 |
| [09 — Économiste FONER](02_ANALYSE_DOCUMENTAIRE/AUDIT_09_ECONOMIE.md) / `economiste_foner` | Avis, méthode et hypothèses | Champs présents ; saisie/calcul non raccordés | Approbation vide reproduite ; accueil | AC-09,10 | P1/P2 |
| [10 — Scientifique INBTP](02_ANALYSE_DOCUMENTAIRE/AUDIT_10_SCIENTIFIQUE.md) / `scientifique_inbtp` | Visa scientifique et preuves | Colonne distincte ; garde de phase manquante | COMPLETED ambigu et modification après SIGNED_OUT ; accueil/file | AC-08,09 | P1 |
| [11 — GAF](03_LOGISTIQUE_COMMUNICATION/AUDIT_11_GAF.md) / `gaf` | Écritures et états financiers réels | Backend réel ; module actif statique | Contrats backend ; écran ST15, clic Nouvelle ligne sans effet | AC-11 | P1 |
| [12 — Responsable enquêtes](03_LOGISTIQUE_COMMUNICATION/AUDIT_12_ENQUETES.md) / `responsable_enquetes` | Contributions, révision et réponses | API présente ; confidentialité/phase défaillantes | Lecture anonyme et création DRAFT ; accueil | AC-01,21 | P1 |
| [13 — Liaison FEC](03_LOGISTIQUE_COMMUNICATION/AUDIT_13_FEC.md) / `liaison_fec` | Consultation industrielle puis remise | Décision serveur ; réexamen incohérent | Accepter/refuser/transmettre reproduit ; accueil/file | AC-04,05,09 | P1 |
| [14 — Communicateur](03_LOGISTIQUE_COMMUNICATION/AUDIT_14_COMMUNICATION.md) / `communicateur` | Message autorisé, diffusion et usagers | Dispatch réel ; modules métier à venir | Contrats dispatch partiels ; accueil et écran ST19 | AC-12 ; accord de diffusion à arbitrer | P2 |
| [15 — SIG BEAU](04_APPUI_TECHNIQUE/AUDIT_15_SIG_BEAU.md) / `sig_beau` | Pièces et traitement SIG si disponible | Fiche de repli ; moteur/clôture non raccordés | Accueil seulement ; traitement/clôture non testé | AC-13 conditionnel | P1 conditionnel |
| [16 — SIG OVD](04_APPUI_TECHNIQUE/AUDIT_16_SIG_OVD.md) / `sig_ovd` | Pièces urbaines et traitement SIG | Même capacité BEAU, sans anomalie déduite | Accueil seulement ; traitement/clôture non testé | AC-13 conditionnel | P1 conditionnel |
| [17 — Opérateur de saisie](04_APPUI_TECHNIQUE/AUDIT_17_INDEXATION.md) / `operateur_saisie` | Indexation, versions, anomalies et remise au chef | Cœur GED réel ; recherches/statistiques à corriger | Trois contenus distincts, VOTE registre/PV génériques, confirmation/introduction ; écranST11 | AC-14,15 | P2 |
| [18 — Administrateur BTC](04_APPUI_TECHNIQUE/AUDIT_18_IT_BTC.md) / `it_btc` | Sauvegarde et exploitation autorisées | Copie SQLite réelle ; reprise globale non qualifiée | Contrats synthétiques backup/paramètres ; accueil | AC-16,17,18 | P1 conditionnel/P2 |
| [19 — Administrateur SG-ITP](04_APPUI_TECHNIQUE/AUDIT_19_IT_SG_ITP.md) / `it_sg_itp` | Continuité et interventions autorisées | CapacitéST18 ; comptes/incidents à venir | Contrats et contexteST18 ; accueil et écranComptes | AC-12,16,17,18 | P1 conditionnel/P2 |

## E. Liste consolidée des anomalies

Les fiches ci-dessous constituent la décision personnelle du directeur après rapprochement des rapports. Elles contiennent rôle, module, attendu, observé, preuve, reproduction, gravité, confiance et recommandation. Le [registre séparé](07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md) reprend les mêmes identifiants pour le suivi. Les priorités conditionnelles ne sont pas des incidents démontrés en production.

### AC-01 — Coordonnées de contributeurs accessibles anonymement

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

### AC-02 — Validation légistique par un IT hors rôle, hors phase et pendant gel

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

### AC-03 — Introduction depuis le tableau de bord sans création des examens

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

### AC-04 — Transmission possible après remplacement de l’accord FEC par un refus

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

### AC-05 — Renvoi SC compatible avec une transmission ultérieure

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

### AC-06 — Sortie persistée avant échec de la transition macro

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

### AC-07 — Examen ISO attribué à SG alors que seul ACGT peut décider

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

### AC-08 — Visas méthodologiques modifiables hors phase et statuts ambigus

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

### AC-09 — Chemin d’assignation analytique vers un lecteur sans décision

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

### AC-10 — Avis économique approuvé sans motivation ni hypothèse renseignée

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

### AC-11 — Budget statique présenté comme suivi réel et création de ligne sans effet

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

### AC-12 — Écrans Communication et Comptes encore à venir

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

### AC-13 — Étape SIG conditionnelle sans clôture applicative retrouvée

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

### AC-14 — Recherche de code GED accessible sans rôle ST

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

### AC-15 — Versions GED légitimes comptées comme doublons de code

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

### AC-16 — Périmètre de sauvegarde et volumes privés incomplets pour reprise globale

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

### AC-17 — Vérifications de sauvegarde supprimables en mode Python optimisé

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

### AC-18 — Preuve historique du mandat et analyses corrigées inégalement conservées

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

### AC-19 — Contrat PV400 divergent du périmètre de lecture404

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

### AC-20 — Motif de décision facultatif sur mobile, obligatoire sur web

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

### AC-21 — Création publique acceptée hors phase d’enquête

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

## F. Fonctions non livrées et besoins distincts des bugs

| Fonction / besoin | Source et constat | Classement |
|---|---|---|
|Décision finale persistante du pôle1 |La vue retourne explicitement409 avec circuit à raccorder |INDISPONIBLE ; préciser son rôle avant la transmission |
|Arbitrage des retards avec décision suivie |Promesse de navigation ; écran principalement liste, ancien composant non monté |Fonction non livrée dans le parcours examiné ; ne pas assimiler tout retard à une faute |
|Service spatial et clôtureSIG |Méthode de modèle et composant orphelin ; guide prévoit fiche de repli |INDISPONIBLE dans le périmètre applicatif retrouvé ; AC-13 conditionnel |
|Communication éditoriale et relations usagers |Placeholders visibles ; dispatch serveur existe |Fonction de poste non raccordée, pas absence de tout canal de communication |
|Comptes/interventions et registre incidents |Placeholders visibles ; console séparée réellement disponible sous droit distinct |FonctionST non livrée ; aucun droit console automatique recommandé |
|Saisie des références/matrices/hypothèses d’examen |Champs de modèles parfois présents sans raccord métier |Fonction incomplète ; références générales et fichiers du dossier déjà présents |
|Chronogramme et jalons propres au review |Tâches possèdent échéances/dépendances ailleurs |Raccordement à définir, pas absence globale de tâches ou de dates |
|PV_SC/registre/annexes/bordereau structurés |Scénario demandé ; deux pièces VOTE acceptées, types limités |Besoin À ARBITRER à partir de la procédure retenue ; pas exigence officielle inventée |
|Reprise applicative complète et registre de preuve |Copie/restitution automatique réelle, tous stockages/services non éprouvés |Qualification opérationnelle manquante ; pas affirmation « jamais restauré » |

Les montants statiques et commandes non raccordées du module financier actif restent des défauts de cette surface existante ; ils ne sont pas reclassés comme un simple besoin nouveau pour minimiser AC-11.

## G. Interface et expérience utilisateur

La structure institutionnelle et les accueils sont lisibles dans les vues inspectées. Les19accueils et huitfocus n’ont pas présenté de débordement horizontal dans les dimensions mesurées. Les sept bascules de thèmeST ont réellement appliqué la classe sombre ; cela ne certifie pas tous les contrastes et états.

La difficulté prioritaire est professionnelle : accéder au geste de décision, lire des montants fondés sur les données et obtenir un effet des commandes proposées. Le parcoursACGT et le budgetGAF apportent des preuves dynamiques de ces réserves. Les modulesComptes et Communication annoncent honnêtement leur indisponibilité.

Les sous-rôles techniques bruts apparaissent dans certains titres. Sur téléphone, thème/cloche sont masqués dans la topbar ; une voie alternative complète et les gestes de menu restent à vérifier. Les filtres et dialogues nécessitent une recette clavier/lecteur d’écran. La capture juridique montre des onglets très peu différenciés : amélioration visuelle possible, sans transformer une observation de lisibilité en blocage métier démontré. [RapportUI/UX et complément du directeur](05_AUDITS_TRANSVERSAUX/UI_UX.md).

## H. Organisation et procédure

Trois référentiels coexistent :19 profils historiques,19postesST v3 et24postes du cataloguePhoenix. Ils n’ont ni les mêmes intitulés ni les mêmes habilitations. La cible septSC/trente-cinqGT ne remplace pas automatiquement les tables historiques huitCTM/trente-huitWG. Aucun compte, mot de passe, mandat ou droit n’a été déduit d’un nom ou d’une structure.

Le guide est daté du29/10/2026. Il distingue déjà approbation d’une demande et attribution de droit, restitution de copie et reprise complète, et réserve les démonstrationsSIG au service éprouvé. Il affirme cependant une garde de phase méthodologique absente du code et contredite par les sondes. Cet écart documentaire ne doit pas masquer le défaut logiciel.

RéceptionPilotage, vote, adoption, homologation et publication restent des actes distincts. Les règlesPhoenix les séparent dans le code ; aucun parcours institutionnel complet ou acte original n’a été certifié par ces essais. La conformité procédurale exige de rattacher chaque transition à la procédure applicable, pas seulement à un statut autorisé. [Conformité institutionnelle](05_AUDITS_TRANSVERSAUX/CONFORMITE_INSTITUTIONNELLE.md).

## I. Travaux prioritaires

1. **Confidentialité et autorisation** : AC-01,02,21 ; limiter les champs publics et contrôler toutes les voies de décision/soumission côté serveur.
2. **Cohérence du circuit** : AC-03..08 ; initialisation commune, retour/reprise, statut courant des avis et sortie atomique. Les sondes d’anomalie doivent devenir des tests qui attendent la conformité après correction.
3. **Parcours et données réelles** : raccorder les décisions et le suivi financier ; mettre en cohérence les fonctions affichées avec les services disponibles.
4. **GED et preuve** : contrôler les recherches, corriger le calcul des doublons, conserver le mandat et les analyses soumises au moment des actes.
5. **Exploitation** : définir puis éprouver un lot de sauvegarde complet et la persistance privée ; contrôles explicites, échecs tracés, repriseisolée datée.
6. **Évolutions et ergonomie** : décider les exigences manquantes et habilitations avant implémentation, puis recetter téléphone/clavier/thèmes et Flutter séparément.

Chaque lot dispose de critères de réception dans [PLAN_CORRECTIONS](07_CONSOLIDATION/PLAN_CORRECTIONS.md). Les [POINTS_A_ARBITRER](07_CONSOLIDATION/POINTS_A_ARBITRER.md) conservent les choix institutionnels et les faux positifs écartés. Aucun calendrier ni responsable nominatif n’est inventé.

## J. Verdict général personnel du directeur

**Partiellement exploitable.** La réception et le socle documentaire/ST peuvent soutenir des opérations ciblées vérifiées sur instance fictive. La chaîne générale ne peut pas être déclarée prête : des défauts de confidentialité et de transition ont été reproduits, certains gestes de poste restent sans interface raccordée, et les parcours critiques jusqu’aux actes finaux ainsi que la reprise globale ne sont pas certifiés.

Ce verdict est limité au périmètre et aux preuves conservées ; il n’est ni une déclaration de panne générale ni une certification de production. La mission d’audit est livrée sans correction automatique. Les corrections pourront être traitées comme un mandat distinct, en conservant les données et les habilitations confirmées.
