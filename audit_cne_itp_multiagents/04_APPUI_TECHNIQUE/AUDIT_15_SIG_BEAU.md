# AUDIT 15 — Cartographe BEAU (`sig_beau`)

Mission spécialisée exécutée par le sous-agent audit15 le 23/11/2026, sur le code courant. Lecture seule ; seul ce rapport est écrit. Aucun test ni rendu navigateur exécuté par cet auditeur : constats **CODE**, scénarios **NON TESTÉ**. L'ancien rapport présent à l'ouverture a été contre-vérifié ; ses qualifications VISIBLE fondées sur la lecture de gabarits ne sont pas reprises.

## 1. Identification

- Mission 15 : ingénieur cartographe SIG BEAU ; sous-rôle historique `sig_beau`, pôle `numerique`, Bureau d'Appui Technique et Numérique.
- Résolution historique : rôle `CARTOGRAPHER`, acronyme BEAU ; OVD donne `sig_ovd`, autre acronyme donne BEAU par défaut (`web/ctc_views.py:73-78,141-146`). Ce repli est une règle du code, pas la preuve d'une nomination BEAU.
- Trois référentiels distincts : 19 sous-rôles historiques CTC ; 19 postes nominatifs ST v3 ; 24 postes institutionnels Phoenix. `sig_beau` n'est pas dans `POSTS` ST v3 mais figure dans `ROLE_POLES` comme `expertise` (`apps/governance/st_matrix.py:15-40`). Ne pas déduire de cette différence un mandat Phoenix ni une erreur de rattachement institutionnelle.
- Périmètre : `web/ctc_views.py`, `CTCProcessus`, routage CTC, shell et dossiers CTC, ancien `serveur_sig.html`, API générique des documents, catalogue des rapports S-SIG, administration Django. Flutter CTC recherché pour des appelants SIG ; parité **NON TESTÉ**.

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, G15 p.40, prévoit le contrôle de la source, date, échelle, coordonnées, périmètre et légende d'une carte, puis une fiche et une réserve remises à la coordination/exploitation habilitée. La transition n'est attendue que si le parcours est raccordé et recetté. D.5 p.9 distingue précisément présence d'une méthode et disponibilité d'un traitement web ; E04 p.15 prévoit un exercice documentaire si le service manque. Ce guide ne certifie donc pas un moteur SIG livré et n'impose ni GeoServer ni PostGIS.

La mission professionnelle comporte un contrôle documentaire réalisable sur fiche, et un traitement spatial applicatif à démontrer séparément. Un dépôt générique ne vaut ni contrôle cartographique ni clôture d'étape.

## 3. Fonctionnalités constatées

| Fonction | Qualification | Preuve et portée |
|---|---|---|
| Résolution des deux profils cartographes et appartenance au pôle numérique historique | CODE | `web/ctc_views.py:73-78,92` ; aucun mandat créé par ce mapping |
| Capacité déclarative `can_upload_maps` commune BEAU/OVD | CODE | `web/ctc_views.py:347` ; le nom d'une capacité ne prouve pas une route de dépôt |
| Dossiers GEOSPATIAL dans la sélection active du poste | CODE | `web/ctc_views.py:416-447` ; le catalogue « Dossiers normatifs » legacy est plus large, §7 |
| Entrée en GEOSPATIAL si `requires_sig=True`, sinon MULTI_REVIEW | CODE | `apps/governance/models.py:770-779,857-865` |
| Méthode de fin SIG et champs auteur/date | CODE | `apps/governance/models.py:867-872` ; aucun appelant applicatif retrouvé dans `web/`, `api/`, `apps/` hors définition |
| Lecture du dossier depuis les assignations | CODE | `web/ctc_views.py:597-615` ; `templates/ctc/app/components/assignations_view.html:81-85` ouvre le lecteur, sans traitement SIG identifié |
| Horodatage et booléen SIG exposés dans le circuit de validation | CODE | `api/v1/validation/views.py:146-172` ; restitution de données, pas action de clôture |
| Dépôt générique d'un document avec auteur courant | CODE | `api/v1/documents/views.py:13-29` ; ce dépôt n'est pas un modèle de couche SIG |
| Rapport documentaire S-SIG, sections cartes/anomalies | CODE | `apps/reporting/catalog.py:31,71` ; accès effectif du cartographe à ce rapport **NON TESTÉ** |
| Classement client `.qgz`/`.shp` comme « map » dans Drive | CODE | `templates/ctc/app/components/drive_view.html:315` ; classification de fichier uniquement, sans preuve de rendu spatial |
| Champs SIG modifiables dans l'admin Django | CODE | `apps/governance/admin.py:384-397` ; voie administrative distincte, sans preuve d'autorisation du cartographe |

Le composant `serveur_sig.html` contient une carte factice, des couches de repli et une zone sans formulaire ni champ fichier (`:14-25,31-68,79-92`). La recherche de son nom dans les inclusions du shell/tableau de bord courant ne retrouve aucun montage. Il est donc **CODE** orphelin, pas **VISIBLE**.

## 4. Fonctionnalités manquantes

| Besoin professionnel et source | Attendu | Comportement actuel et preuve | Conséquence / qualification |
|---|---|---|---|
| Référence contrôlable d'une carte, G15 p.40 | Source, date, échelle, coordonnées, réserve liées au dossier | Champs SIG du processus limités à besoin/auteur/date/dépôt IT (`models.py:770-783`) ; aucun objet de couche retrouvé | Fiche cartographique spécialisée **INDISPONIBLE** dans le périmètre ; dépôt/rapport génériques possibles mais raccordement **NON TESTÉ** |
| Traitement et consultation des couches, D.5 p.9 | Fichier conservé, dossier, auteur, stockage et résultat vérifiables si service disponible | Ancien composant annonce backend à connecter (`serveur_sig.html:20`), `sig_layers` seulement référencé dans ce gabarit (`:31`) ; aucune route spécialisée retrouvée | Moteur SIG et dépôt de couche **INDISPONIBLE** ; besoin d'implémentation **À ARBITRER**, pas promesse de livraison du guide |
| Fin d'étape applicable, D.5/G15 | Passage GEOSPATIAL → MULTI_REVIEW démontrable par acteur habilité | Méthode présente mais pas d'appelant web/API retrouvé (`models.py:867-872` ; routes CTC `web/urls.py:205-229`) | Clôture par parcours cartographe **INDISPONIBLE** ; blocage conditionnel à recetter |
| Applicabilité du SIG | Décideur et motif du booléen identifiables | `requires_sig` existe et est exposé à l'admin (`admin.py:394`), aucun formulaire métier ordinaire retrouvé | Procédure et habilitation d'activation **À ARBITRER** ; ne pas supposer que tous les dossiers requièrent SIG |
| Conservation/remise de la fiche, G15 p.40 | Destinataire et preuve de relecture | Type de rapport S-SIG et documents génériques présents ; lien spécialisé à l'étape non trouvé | Remise professionnelle via ces voies **NON TESTÉ**, absence globale de documents écartée |

Aucun modèle nommé `GeospatialReview` n'est requis en tant que tel par les sources : son absence n'est pas une anomalie autonome. Même réserve pour le choix d'un fournisseur cartographique ou d'une base spatiale.

## 5. Problèmes d'interface

- **CODE** : aucun module SIG monté retrouvé dans le shell actuel `templates/ctc/app/app.html` ni dans `dashboard_module.html`. L'ancienne carte ne peut pas être décrite comme visible ni ses couches comme données actuellement affichées.
- **CODE** : une assignation GEOSPATIAL reçoit un lien de lecture (`web/ctc_views.py:610`) et non une action spécialisée. Le lecteur doit être ouvert en navigateur pour constater le parcours exact : **NON TESTÉ**.
- **CODE** : le filtre GEOSPATIAL et sa pastille existent (`dossiers_view.html:28,117-121`) ; ce sont des éléments de consultation, sans preuve d'action de traitement.
- **CODE** : monter l'ancien composant tel quel exposerait un bouton de dépôt sans gestionnaire et des cases sans effet (`serveur_sig.html:23-25,31-68,90-92`). Risque futur de confusion, pas défaut visuel actuellement observé.
- Lisibilité mobile, navigation clavier, contraste, temps de chargement et thèmes : **NON TESTÉ** par cet auditeur.

## 6. Bugs et incohérences

| Identifiant | Module, comportement et reproduction proposée | Preuve | Gravité / confiance / limite |
|---|---|---|---|
| A15-01 | Circuit SIG : sur dossier fictif reçu/indexé, activer légitimement `requires_sig`, valider l'introduction puis chercher la clôture cartographe. Le modèle entre en GEOSPATIAL mais aucune route de fin SIG n'est retrouvée | `models.py:857-872`, recherche des appelants ; `web/urls.py:205-229` | P1, confiance élevée sur l'absence d'appelant dans le périmètre ; **CODE**, essai **NON TESTÉ**. L'admin possède des champs éditables, ce qui ne constitue pas une recette métier |
| A15-02 | Parcours du cartographe : ouvrir son tableau de bord puis son assignation ; aucune interface spécialisée montée retrouvée alors que la fonction historique annonce un dépôt | `ctc_views.py:347,597-615`, shell courant, ancien `serveur_sig.html` | P2, confiance moyenne ; **CODE**, navigateur **NON TESTÉ**. Le Guide conditionne explicitement le parcours SIG ; classer aussi comme fonction inachevée, sans double comptage |
| A15-03 | Catalogue legacy : les dossiers normatifs sont chargés sans filtre de sous-rôle, contrairement à la sélection active GEOSPATIAL | `ctc_views.py:702-710` contre `:416-447` | **À ARBITRER**, confiance élevée sur CODE ; étendue de lecture souhaitée non établie. Pas de fuite démontrée |
| A15-04 | Identité de sous-rôle : un CARTOGRAPHER de structure inconnue devient BEAU par repli | `ctc_views.py:73-78,141-146` | P3, confiance élevée sur CODE ; corriger/valider le référentiel avant de traiter cette règle comme mauvaise habilitation |

Faux positifs écartés de l'ancien rapport : absence de route SIG ≠ défaut de protection d'une route existante ; dépôt générique ≠ dépôt SIG ; même droit BEAU/OVD ≠ bug ; type S-SIG ≠ promesse de moteur spatial ; gabarit lu ≠ capture ; numéro de mission 15 ≠ poste institutionnel Phoenix 15.

## 7. Permissions

| Contrôle | BEAU | OVD | Preuve / qualification |
|---|---|---|---|
| Résolution historique | BEAU et repli autre structure | acronyme OVD | `ctc_views.py:73-78` — CODE |
| `can_upload_maps` | oui | oui | `ctc_views.py:347` — CODE, déclaratif |
| Étape active proposée | GEOSPATIAL | GEOSPATIAL | `ctc_views.py:421-422` — CODE |
| Décision d'introduction | coordonnateur requis, pas le cartographe | idem | `ctc_views.py:1480-1482` — CODE ; refus légitime |
| Droit serveur spécialisé dépôt/clôture SIG | aucune route retrouvée à exercer | idem | **INDISPONIBLE**, ne pas déclarer une écriture non autorisée |
| Poste ST v3 cartographe dédié | absent de POSTS ; alias `expertise` | idem | `st_matrix.py:15-40` — CODE ; correspondance institutionnelle **À ARBITRER** |

Le Guide G16 p.41 dit expressément que l'exercice OVD ne permet pas de déduire une différence de droits. La distinction de données à contrôler (coordonnées BEAU, date/légende OVD) reste professionnelle.

API documentaire générique : connexion exigée, auteur courant à la création, suppression réservée à l'auteur ou au staff (`api/v1/documents/views.py:17,25-38`). Le queryset global et les opérations de modification méritent un audit transversal ; aucun essai interutilisateurs exécuté ici. Ces contrôles ne remplacent pas des permissions de couche SIG.

## 8. Expérience utilisateur

Le cartographe peut être orienté vers un dossier et lire sa phase, mais aucun parcours intégré de contrôle cartographique, couche ou clôture n'est établi. Une personne occupant ce poste ne peut pas compter sur la plateforme pour effectuer toute la chaîne SIG. Elle peut suivre l'exercice documentaire prévu par le guide et conserver une fiche par un canal habilité, dont le raccordement concret doit être vérifié.

| Cas professionnel | Résultat à vérifier | Niveau actuel |
|---|---|---|
| Normal | Dossier applicable, contrôle carte, réserve, remise puis clôture par acteur habilité | CODE entrée/lecture ; fin métier INDISPONIBLE ; parcours NON TESTÉ |
| Donnée manquante | Carte sans source/coordonnées : fiche de réserve et absence de déclaration de clôture | exigence Guide G15 ; contrôle applicatif NON TESTÉ |
| Opération interdite | Cartographe tentant validation d'introduction : refus serveur attendu | CODE rôle coordonnateur ; NON TESTÉ |
| Erreur plausible | Fichier classé « map » mais inexploitable : ne pas confondre classement et traitement | CODE classement Drive ; validation spatiale INDISPONIBLE |
| Retour/correction | Couche corrigée après réserve : nouvelle référence, relecture, conservation de la réserve antérieure | voie spécialisée INDISPONIBLE ; rapport/document générique NON TESTÉ |

## 9. Recommandations

1. Décider le périmètre SIG et la procédure de continuité avant d'activer `requires_sig` dans un circuit opérationnel ; ne pas supprimer une exigence institutionnelle par commodité technique.
2. Recetter A15-01 sur dossier isolé : entrée, destinataire, pièces, contrôle, clôture, auteur/date et réception par l'acteur suivant. Documenter explicitement les étapes non disponibles.
3. Si le service est retenu, définir les métadonnées cartographiques, formats, stockage privé, réserves et références de versions ; choisir l'architecture après cette décision, sans imposer un produit absent des exigences.
4. Prévoir une action serveur de clôture avec mandat/rôle confirmé, bonne étape, dossier accessible, pièces/prérequis, conflit de révision, gel et trace ; ne pas exposer la méthode du modèle sans ces contrôles.
5. Conserver une présentation honnête des limites : ancien composant orphelin documenté, pas de couches de repli présentées comme production. Vérifier accès au rapport S-SIG et canal de remise avant de l'enseigner.
6. Arbitrer le repli de structure inconnue vers BEAU et l'étendue de lecture legacy ; aucun mandat ou droit nouveau ne doit découler d'un acronyme seul.
7. Tester les cinq cas ci-dessus et comparer BEAU/OVD sans inventer une séparation de droits. Vérifier desktop/mobile et thèmes une fois le parcours raccordé.

## 10. Verdict individuel

**Partiellement fonctionnel.** L'identification historique, l'aiguillage d'étape et la lecture existent dans le code. Le traitement cartographique intégré et la sortie applicative GEOSPATIAL ne sont pas établis ; l'ancien serveur SIG est un composant orphelin. Le risque de blocage concerne les dossiers où `requires_sig=True`, pas automatiquement tous les dossiers.

Le guide reconnaît cette limite et autorise un contrôle documentaire sur fiche ; il ne permet pas de conclure à un SIG opérationnel. Aucun test, rendu navigateur, fichier spatial ni mandat réel n'a été exercé par cet auditeur. Les verdicts dynamiques éventuels du directeur doivent être ajoutés comme preuves distinctes, sans attribuer leur exécution à ce sous-agent.
