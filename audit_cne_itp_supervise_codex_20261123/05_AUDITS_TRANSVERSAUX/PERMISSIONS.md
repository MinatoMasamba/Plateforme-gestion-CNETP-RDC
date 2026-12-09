# Mission transversale B — Cohérence des permissions

Audit du 23 novembre 2026, révision de référence `e610a29d`. Inspection indépendante en lecture seule ; aucun test autonome, compte réel, permission ou code applicatif modifié. Les mentions **TESTÉ** ci-dessous désignent les sondes exécutées par le directeur dans son environnement synthétique isolé. Aucune vérification de configuration de production, de secret, de session réelle ou de résistance en charge n'est revendiquée. Aucun constat **VISIBLE** n'est revendiqué dans ce rapport.

## 1. Périmètre et séparation des référentiels

Trois référentiels coexistent :

- **19 sous-rôles historiques CTC**, dérivés de `CTCMembership.role` et parfois de l'acronyme de structure (`web/ctc_views.py:50-85`). Ce sont les dix-neuf missions spécialisées ; leur numéro n'est pas un numéro de poste institutionnel.
- **19 postes nominatifs ST v3**, coordination et quatre pôles, définis par `apps/governance/st_matrix.py:15-35`. Certains sous-rôles historiques n'ont aucun poste dédié dans cette matrice. Quatre postes d'adjoint, deux postes de juriste et deux postes GAF partagent des sous-rôles. La présence d'un alias dans `ROLE_POLES` n'est pas un mandat.
- **24 postes du référentiel Phoenix**, liés à une version d'organisation et à des mandats/habilitations. Le proxy `NominationCTC` conserve explicitement cette référence (`phoenix_models.py:385-391`). Ce référentiel n'accorde pas automatiquement les actions des écrans historiques.

Le contexte CTC privilégie un mandat ST en cours, puis se replie sur l'adhésion historique (`ctc_views.py:132-138,248-269`). Les opérations ST spécialisées exigent au contraire `actor_mandate`, un expert actif, un utilisateur actif et un poste confirmé (`st_operations.py:20-27`). Les droits Phoenix de dossier passent par `HabilitationAction`, pas par une correspondance de titre (`phoenix_services.py:112-151`). Ces régimes doivent être évalués séparément ; leur coexistence n'est pas, à elle seule, une faille.

## 2. Matrice synthétique des dix-neuf profils historiques

Cette matrice décrit les barrières serveur retrouvées, pas la disponibilité ou l'ergonomie des boutons. **CODE** sauf mention explicite **TESTÉ**. Une attribution manquante n'autorise jamais le directeur ou un administrateur à s'auto-attribuer le poste.

| Mission / profil | Action correspondant au poste | Barrière serveur constatée | Portée et réserve |
|---|---|---|---|
| 01 `coordonnateur_principal` | Introduction, renvoi, transmission | Sous-rôle principal/adjoint ; prérequis du processus (`ctc_views.py:1350-1370,1479-1492,1553-1593`) | ST v3 poste01 ; les incohérences de transmission sont des garde-fous métier insuffisants, pas une absence de contrôle du rôle. |
| 02 `coordonnateur_adjoint` | Mêmes opérations de coordination | Même ensemble de sous-rôles que le principal | ST v3 postes02-05 ; une suppléance uniquement activée par absence n'est pas une exigence démontrée. |
| 03 `assistant_executif` | Réception, décision sur demandes | Réception contrôlée réservée ST-V3-06 (`st_admin.py:16-20`) ; ancienne réception et demandes sur sous-rôle (`ctc_views.py:1460-1461,1124-1135`) | Deux voies distinctes ; approbation d'une demande n'est pas une attribution de droits. |
| 04 `veille_acgt` | Décision ISO | Sous-rôle exact, examen attribué à soi, étape MULTI_REVIEW, gel (`ctc_views.py:1256-1286`) | **TESTÉ directeur** : un examen attribué au profil SG n'est pas décidable par SG ; l'algorithme d'affectation est incohérent avec la barrière. |
| 05 `veille_sg` | Consultation/appui ISO | Ne peut pas prendre la décision ISO réservée ACGT | Refus403 **TESTÉ directeur**, légitime ; aucun mandat de décision SG n'en découle. |
| 06 `expert_juridique` | Examen normatif et avis juridique ST | ST : co-chefs13/14, confirmation par autre auteur (`st_legal.py:18-20,132-148`) | **TESTÉ directeur** : l'ancien `validate-ctc` accepte un IT doté du flag CTC, sans assignation juridique ; défaut distinct du double contrôle ST. |
| 07 `sauvegardes_ci` | Décision écologique | Sous-rôle exact, propriétaire de l'examen, étape MULTI_REVIEW et gel (`ctc_views.py:1250-1286`) | Motif/conditions et retour relèvent aussi de la qualité métier ; aucun droit économique implicite. |
| 08 `planification_recons` | Validation du chronogramme | Sous-rôle exact et planificateur affecté (`ctc_views.py:1201-1206`) | **TESTÉ directeur** : modification acceptée après INDUSTRIAL ; absence de garde de phase malgré contrôle de personne. |
| 09 `economiste_foner` | Décision économique | Sous-rôle exact, examen attribué à soi, étape MULTI_REVIEW et gel | `ECONOMIST` n'exige pas l'acronyme FONER dans le mapping actuel (`ctc_views.py:64`) ; ancien faux positif écarté. |
| 10 `scientifique_inbtp` | Visa scientifique | Sous-rôle exact et scientifique affecté (`ctc_views.py:1207-1212`) | **TESTÉ directeur** : modification après SIGNED_OUT ; le planificateur ne peut pas écrire la colonne scientifique par sa propre branche. |
| 11 `gaf` | Préparer les écritures et opérations financières | Registre FINANCE réservé ST-P3 ; confirmation chef du même pôle, auteur distinct (`st_operations.py:180-183,203-223`) | API paiements dispose de `IsSTFinance` (`permissions.py:37-54`) ; pas d'absence générale de permissions GAF. |
| 12 `responsable_enquetes` | Modération des contributions | `review` utilise `IsCTCCoordinator` ; régime ST actif limité coordination, régime historique `is_ctc_staff` (`public/views.py:25-30`, `permissions.py:22-34`) | Droit métier du responsable à arbitrer ; ne pas affirmer un refus universel dans les deux régimes. Lecture publique des coordonnées **TESTÉ directeur**. |
| 13 `liaison_fec` | Avis industriel | Sous-rôle FEC, examen attribué à soi et processus INDUSTRIAL (`ctc_views.py:1304-1322`) | **TESTÉ directeur** : approbation puis refus n'empêche pas la transmission ; rôle vérifié mais décision courante mal rapprochée. |
| 14 `communicateur` | Préparer et diffuser sous autorisation | Dispatch SC/GT exige un mandat ST confirmé et cible valide (`dispatch_services.py:32-63`) | Aucun pouvoir autonome de publication publique déduit ; la console App Store a un contrôle séparé. |
| 15 `sig_beau` | Traitement SIG | Drapeau de capacité et visibilité historiques ; aucune route de dépôt/clôture métier retrouvée par l'audit spécialisé | Absence d'endpoint ne constitue pas une faille d'écriture. Droits identiques OVD/BEAU ne sont pas un bug sans règle contraire. |
| 16 `sig_ovd` | Traitement SIG OVD | Même régime que BEAU, résolution via acronyme OVD (`ctc_views.py:74-77`) | Pas de mandat ST v3 automatiquement dérivé de ce profil historique. |
| 17 `operateur_saisie` | Indexer ; chef confirme | GED : ST-V3-10/11 ; confirmation réservée10 ; lecture coordination (`st_ged.py:24-32,255-275`) | **TESTÉ directeur** : trois versions puis confirmation/introduction possibles ; exception de lecture `code-lookup` accessible à un compte sans rôle. |
| 18 `it_btc` | Sauvegarde/Drive | `can_admin_system` vérifié serveur ; rôle legacy BTC (`ctc_settings_views.py:68-73,86-90`, `ctc_views.py:81-83`) | Pas de poste dédié dans les19 ST v3 ; aucun droit de décision normative légitime induit par la fonction IT. |
| 19 `it_sg_itp` | Exploitation SG-ITP | Même capacité technique ; ST v3 poste18 et chef pôle4 (`st_matrix.py:90`) | Les privilèges IT et la console d'administration institutionnelle sont distincts ; le contrôle technique ne donne pas le droit d'attribuer tout mandat. |

## 3. Session, CSRF, JWT et accès direct

### Authentification

**CODE** : middleware session, CSRF et authentification Django actifs (`config/settings.py:57-60`). Les API DRF utilisent `SessionAuthentication` et `JWTAuthentication` (`settings.py:193-200`). La session impose le contrôle CSRF pour les écritures authentifiées ; JWT utilise l'en-tête Bearer. Durées, rotation et révocation du refresh sont configurées (`settings.py:221-233`). Ce sont des réglages du code : expiration effective d'un jeton, révocation et cookies de production restent **NON TESTÉ** dans cette mission.

Les sondes directeur emploient `force_login` et un client de test ; elles prouvent les contrôles applicatifs atteints par ces requêtes. Elles ne certifient pas un parcours de connexion utilisateur, la résistance CSRF en navigateur, ni la sécurité d'un proxy de production. Aucune désactivation de CSRF n'est recommandée pour faciliter un essai.

### Mandats, dates et version

**CODE** : `active_st_mandate` filtre version ST sélectionnée, capacité ORGANISATION, statut ACTIVE et bornes de dates (`phoenix_runtime.py:50-68`). `actor_mandate` ajoute utilisateur/expert actifs et statut du poste (`st_operations.py:20-27`). Les dates et la référence de nomination sont exigées par la validation du modèle lorsqu'un mandat devient ACTIVE (`phoenix_models.py:359-377`). Ne pas présenter le filtrage tolérant une date nulle comme une faille démontrée sans vérifier ce contrôle de modèle.

**CODE** Phoenix : `has_organisation_action` vérifie l'utilisateur propriétaire du mandat, expert actif, version autorisée, mandat actif, référence et date, habilitation activée, périmètre, dates et source de délégation (`phoenix_services.py:112-151`). Une lecture documentaire peut rester autorisée sur une version suspendue/archivée ; une écriture exige ACTIVE. Ce choix explicite n'est pas une habilitation d'écriture par simple appartenance.

### Révisions et accès objet Phoenix

**CODE** : `/api/v2/organisation/` est une API d'organisation, pas une nouvelle API mobile. Les opérations dossier exigent `mandate` et `revision` (`api/v2/organisation.py:148-151,173-180`), chargent un dossier accessible et un mandat appartenant à l'utilisateur. Le service revalide habilitation, poste/organe confirmés, circuit validé, suspension et verrou (`phoenix_workflow.py:50-63`). Révision obsolète ou course détectée donnent `PhoenixConflict`, converti409 (`phoenix_workflow.py:66-72`, `api/v2/organisation.py:33-35`). Le contrôle existe **CODE** ; ce rapport n'invente pas une nouvelle exécution spécifique de toutes les combinaisons de mandat expiré/révision périmètre.

## 4. Anomalies de permissions à consolider

Les identifiants ci-dessous sont locaux à cette mission et doivent être dédupliqués dans le rapport général. Aucune exposition de données réelles n'a été essayée.

### PERM-01 — Coordonnées des contributions accessibles sans authentification

- **Attendu** : un accès public aux contributions ne doit pas rendre accessibles les coordonnées de contact et la file de modération interne sans décision de diffusion explicite.
- **Observé, TESTÉ directeur** : GET anonyme du détail renvoie200 et l'adresse synthétique ; GET anonyme `pending_review/` renvoie200 et la même donnée synthétique.
- **Cause CODE** : `get_permissions` autorise list/retrieve et retombe AllowAny pour pending_review malgré son décorateur IsAuthenticated (`public/views.py:25-30,111-121`). Serializers publics incluent nom, email, organisation, notes et identité de révision (`public/serializers.py:11-16,37-42`). La description « readonly pour les leurs » ne correspond pas au queryset global (`views.py:40-52`). L'exposition de chaque champ/route n'a pas été exécutée séparément ; ne pas étendre sans preuve les résultats du détail et de pending_review.
- **Reproduction isolée** : créer une contribution fictive ; client anonyme ; GET détail puis pending_review ; vérifier présence du champ de contact sans enregistrer sa valeur réelle.
- **Preuves** : `06_PREUVES/RESULTATS_TESTS/sondes_audit.py:20-27`, `sondes_complementaires.py:10-16` et leurs logs (10 et5 sondes réussies).
- **P1, confiance élevé**. Recommandation : serializers publics minimaux séparés des serializers internes ; permissions et queryset explicitement définis par action ; tests négatifs sur les deux voies. L'application réelle des obligations de publication est **À ARBITRER**, sans diffusion par défaut des contacts.

### PERM-02 — `validate-ctc` accorde la décision légistique à un flag trop général

- **Attendu** : décider au titre du poste/mandat habilité, sur l'examen attribué, dans la phase et le circuit applicables, sans écriture pendant le gel.
- **Observé, TESTÉ directeur** : un utilisateur fictif IT_ADMIN avec `is_ctc_staff=True` valide un examen non assigné ; HTTP200 et REVIEW_COMPLETED. Une autre sonde confirme HTTP200 avec gel actif et processus SIGNED_OUT.
- **Cause CODE** : contrôle interne limité à `is_ctc_staff`/superuser, sans rôle juridique ou assignation (`validation/views.py:121-132,269-303`). Aucun garde de gel, phase, circuit ni état final retrouvé dans cette action. L'espace d'avis juridique ST a, lui, une barrière de co-chefs et un double contrôle : ne pas lui attribuer le défaut de l'ancienne action.
- **Reproduction isolée** : compte fictif IT + flag CTC ; examen sans légiste ; POST validate-ctc ; répéter sur autre dossier signé avec gel activé ; lire statut après réponse.
- **Preuves** : `sondes_audit.py:105-113`, `sondes_complementaires.py:18-27` ; logs correspondants.
- **P1, confiance élevé**. Recommandation : faire appliquer le même service d'autorisation métier sur toutes les voies de décision ; contrôler rôle/mandat, assignation, circuit, phase, gel et statut. Définir séparément les pouvoirs de secours d'un administrateur ; ne pas déduire une exception de son accès à la console.

### PERM-03 — Recherche de codes GED sans habilitation GED

- **Attendu** : un compte sans périmètre GED ne consulte pas référence, SC, justificatif de code et auteur interne.
- **Observé, TESTÉ directeur** : compte fictif authentifié sans rôle : `GET /api/v1/st/ged/`403, mais `GET .../code-lookup/?code=...`200 avec métadonnées d'un code synthétique existant.
- **Cause CODE** : `AdminBase` exige seulement IsAuthenticated ; `code_lookup` ne passe pas par `service.actor`/périmètre. `code_check` présente le même manque de contrôle dans le code, mais n'a pas été sondé séparément (`st_admin_views.py:33-34`, `st_ged_views.py:361-381`). Les autres actions qui délèguent à un service contrôlé ne deviennent pas ouvertes pour autant.
- **Preuves** : `sondes_ged.py:7-16`, `contre_verifications_ged.log` (2 sondes réussies).
- **P2, confiance élevé** pour code-lookup ; moyen sur l'extension à code-check. Recommandation : appliquer contrôle de rôle et d'objet avant toute recherche et limiter les métadonnées retournées ; tester compte anonyme, compte authentifié hors ST, autre pôle et lecteur habilité.

### PERM-04 — Création publique hors phase d'enquête

- **Observé, TESTÉ directeur** : action standard create accepte une contribution sur une norme DRAFT (201), contrairement à `submit_for_norm` qui vérifie PUBLIC_INQUIRY.
- **Cause CODE** : ModelViewSet.create est AllowAny et `norme` écrivable ; garde de phase uniquement dans la voie spécifique (`public/views.py:25-27,54-76`, `serializers.py:12,18-20,23-26`).
- **Preuve** : `sondes_audit.py:29-34`, `contre_verifications.log`.
- **P1, confiance élevé** pour l'intégrité de la consultation. Ce défaut n'accorde pas une décision institutionnelle ; le rapprocher des parcours/enquêtes et le dédupliquer avec la mission12. Recommandation : service commun de soumission avec phase, version/période si applicable et données de proposition immuables après dépôt.

### PERM-05 — Garde de phase absente pour les deux visas méthodologiques

- **TESTÉ directeur** : le planificateur affecté peut rejeter après INDUSTRIAL ; le scientifique affecté peut rejeter après SIGNED_OUT. L'identité et l'assignation sont contrôlées, mais la phase et la cohérence du drapeau de complétude ne le sont pas.
- **Preuves** : `ctc_views.py:1193-1220`, `sondes_audit.py:36-45`, `sondes_complementaires.py:51-60` ; logs correspondants.
- **P1, confiance élevé** ; à consolider comme défaut de transition métier commun aux missions08/10, sans inventer de contrôle d'accès croisé inexistant. Recommandation : borner l'état de modification, gérer réouverture explicite et recalculer la complétude avant transmission.

## 5. Refus légitimes et faux positifs écartés

1. **SG-ITP→décision ISO403** : la séparation avec ACGT est explicitement contrôlée. L'attribution au premier ISO_EXPERT peut désigner SG ; c'est cette incohérence qui bloque, pas un droit SG manquant à accorder automatiquement (`ctc_views.py:149-180,1271-1274` ; sonde ISO du directeur).
2. **Approbation d'une demande ≠ octroi d'une habilitation** : le Guide formateur V3 D.6 et D.9 sépare les deux. Ne pas corriger cette séparation en créant automatiquement des mandats.
3. **Droits BEAU/OVD identiques** : la distinction de livrables ne prouve pas des autorisations différentes. Aucune écriture SIG n'est démontrée ouverte à tort du seul fait d'un bouton historique.
4. **Chefs/GAF** : les paiements ont une permission dédiée ; les registres ST imposent contrôle par chef du même pôle et auteur distinct. La confirmation propre est légitimement refusée (`permissions.py:37-54`, `st_operations.py:210-220`).
5. **Audit « vide »** : faux au niveau global. `build_traceability` ajoute `JournalMigration` et l'historique personnel ; les événements de registres enregistrent le mandat (`ctc_experts.py:171-200`, `st_operations.py:227-230`). Des portées AuditLog croisées non alimentées restent une réserve ciblée, pas une preuve d'absence totale de contrôle.
6. **Anciennes notes « perdues »** : le middleware LEGACY crée `AuditTextChange` avec ancien et nouveau texte (`ctc_audit.py:136-140`). Ne pas confondre absence d'écran métier et absence de conservation. Les actes Phoenix ont une autre journalisation.

## 6. PV administratif : conflit de périmètre à résoudre sans élargissement aveugle

**TESTÉ directeur** : `tests/test_post6_administration.py::test_pv_versions_freeze_on_submission_no_auto_approval` échoue : 404 obtenu pour le coordonnateur au lieu du400 attendu (`suite_ciblee.log`, suite139 réussites/1 échec). Le test ne montre ni signature indue ni lecture excessive.

**CODE** : `ReunionViewSet.get_queryset` restreint d'abord l'utilisateur sans flag staff/CTC aux réunions où il est participant, organisateur ou membre de bureau (`meetings/views.py:64-75`). Il intersecte ensuite avec `visible_meetings` du mandat (`:76-85`), alors que ce service inclut toutes les réunions CTC pour ST-V3-01..07 (`st_permissions.py:47-57`). `MeetingScopedRecords` réutilise ce queryset puis `sign` appelle get_object avant le garde administratif (`meetings/views.py:774-778,829-840`). Cela explique le404 avant le400, sans prouver un défaut d'authentification.

**P2 à arbitrer, confiance élevé sur la contradiction CODE et le résultat ; politique de lecture à confirmer**. Définir si le mandat coordination doit, seul, ouvrir les réunions CTC. Si oui, corriger la composition des périmètres et les tests ; sinon adapter le contrat du test et documenter la participation requise. Ne pas donner `is_ctc_staff` global uniquement pour obtenir le400. Aucune signature réelle ou forcée n'est proposée.

## 7. Limites et recommandations de validation

Les sondes utilisent des objets synthétiques, clients Django et un périmètre isolé. Elles ne constituent pas un audit exhaustif de tous les endpoints, de toutes les variantes JWT/session, des administrateurs Django, de l'infrastructure ni des fichiers privés de production. Les règles de chaque poste doivent être vérifiées en accès direct, indépendamment du masquage d'un bouton. Les contrôles d'expiration, désactivation, mandat terminé, délégation expirée et révision concurrente restent à compléter dans une matrice négative explicite si leurs résultats individuels ne sont pas déjà conservés par le directeur.

Priorités : fermer PERM-01 et PERM-02, puis harmoniser les services communs pour PERM-03/04/05 ; conserver les refus légitimes. Avant toute bascule ST, documenter le régime historique conservé, les droits effectifs des flags et le rôle de STAccessPolicy. Les actions `/legistic-reviews/set-step/` et autres voies de transition fondées sur le flag CTC méritent une investigation ciblée **NON TESTÉ**, sans les qualifier ici de contournement démontré.

**Verdict transversal : Partiellement fonctionnel.** Les services ST/Phoenix disposent de contrôles de mandats, de périmètres, d'indépendance et de révisions substantiels. Des voies historiques ou auxiliaires appliquent toutefois une politique plus large et plusieurs exceptions ont été reproduites par le directeur. Aucun P0 n'est démontré dans le périmètre étudié ; l'absence de P0 constaté ne certifie pas la production.
