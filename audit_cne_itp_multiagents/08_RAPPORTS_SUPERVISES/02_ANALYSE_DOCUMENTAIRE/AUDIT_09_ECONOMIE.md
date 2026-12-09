# AUDIT 09 — Économiste FONER (`economiste_foner`)

Audit indépendant du 23 novembre 2026, révision de reconnaissance `e610a29d`. Lecture seule ; aucun test ni rendu navigateur exécuté par cet auditeur. Les niveaux ci-dessous sont CODE, NON TESTÉ, INDISPONIBLE ou À ARBITRER. Un ancien gabarit lu n'est pas une preuve VISIBLE.

## 1. Identification

- Mission 09 ; pôle historique Analyse et ingénierie documentaire (`web/ctc_views.py:89-90`).
- Rôle historique `ECONOMIST` → `economiste_foner`, **sans condition d'acronyme FONER** dans le mapping courant (`web/ctc_views.py:64`). Un mandat ST portant explicitement un sous-rôle prime sur ce repli (`web/ctc_views.py:132-138`).
- Modules : `EconomicReview`, initialisation des examens, décision `/ctc/revue/economique/<id>/`, assignations et lecteur de norme ; synthèse Pilotage et audit transversal.
- Ce sous-rôle figure dans les alias `ROLE_POLES['expertise']`, mais pas comme poste nominatif dans les 19 lignes ST v3 (`apps/governance/st_matrix.py:15-39`). Les 19 profils historiques, 19 postes ST v3 et 24 postes institutionnels Phoenix sont trois référentiels distincts. Aucune habilitation n'est déduite d'une institution ni d'un nom.

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, fiche G09 p.34, prévoit : recevoir un examen attribué et des hypothèses, vérifier unités, quantités, méthode et sources, produire un avis économique motivé, conserver notes/statut/auteur/dates et rouvrir le résultat. Il précise que ce poste n'atteste pas un paiement. Le Manuel CTC v1 du 29/10/2026, §6.3 p.14, annonce une matrice d'impacts économiques.

Le modèle décrit une évaluation du cycle de vie et possède des champs de coût et d'actualisation (`apps/validation/models.py:91-105`). Cela établit un objectif produit ; ni le guide ni le modèle ne définissent ici une formule économique officielle. Un calcul automatique, ses unités et sa méthode restent À ARBITRER avant implémentation.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve | Limite |
|---|---|---|
| Examen économique unique par norme, expert facultatif, coûts, durée, taux, coût cycle de vie, notes et dates | CODE `apps/validation/models.py:91-105` | Aucun lien à une version précise du texte ; objet global de norme |
| Création et attribution au premier membre `ECONOMIST` éligible par id, notification ; complément d'assignation si expert encore vide | CODE `web/ctc_views.py:153-189` | Pas de répartition de charge ni de réattribution d'un examen déjà attribué dans ce service |
| File d'examens attribués encore PENDING/ASSIGNED/IN_REVIEW | CODE `web/ctc_views.py:450-470` | Les décisions sortent de cette file ; ce n'est pas un historique métier |
| Assignation économique donnant accès au lecteur du dossier | CODE `web/ctc_views.py:618-638`, `templates/ctc/app/components/assignations_view.html:81-85` | Le lien « Ouvrir le dossier » prend priorité sur l'ancre d'action |
| POST APPROVED/REJECTED, notes, début/fin, mise à jour de l'examen | CODE `web/ctc_views.py:1250-1287` | Aucun champ chiffré lu par cette vue ; notes vides acceptées |
| Contrôles de connexion, gel, rôle exact, attribution individuelle et étape MULTI_REVIEW | CODE `web/ctc_views.py:1246-1277` | Contrôles non exécutés par cet agent ; absence de garde explicite `circuit_version` dans cette vue |
| Passage CTC à INDUSTRIAL exigeant statut économique APPROVED | CODE `apps/governance/models.py:874-891` | Une acceptation sans hypothèses saisies satisfait ce volet |
| Audit des modifications, conservation des anciennes et nouvelles notes sous contexte de requête LEGACY | CODE `apps/core/ctc_audit.py:19-29,45-61,124-140` | N'est pas une vue métier de relecture ; l'audit exclut les normes non LEGACY |
| Synthèse économique Pilotage, affichage du montant s'il existe | CODE `web/pilotage_views.py:967-970`, `templates/pilotage/dashboard.html:490-500`, `templates/pilotage/composants/widget_validation_financiere.html:8-16` | Montant nul non affiché ; synthèse réservée par `can_audit_financials`, pas fuite établie |
| Réutilisation des statuts et dates des examens dans les sources de rapports | CODE `apps/reporting/services.py:94-100` | Ne reprend pas ici les hypothèses chiffrées ni la démonstration du calcul |

## 4. Fonctionnalités manquantes

| Besoin et source | Comportement attendu | Comportement actuel et preuve | Conséquence / qualification |
|---|---|---|---|
| Enregistrer l'avis attribué et le rouvrir — Guide G09 p.34 | Accès effectif à un formulaire et au résultat depuis l'assignation | Ancien formulaire `matrice_impacts_eco_env.html:7-22` existe, mais aucun include actuel retrouvé ; dashboard courant n'inclut que les graphiques (`dashboard_module.html:268`). Assignations → lecteur seul ; aucune référence économique trouvée dans ce lecteur | INDISPONIBLE dans le parcours CTC étudié ; serveur décisionnel encore CODE. Recette navigateur nécessaire |
| Examiner hypothèses chiffrées/méthode/sources — Guide G09 p.34, modèle | Valeurs et justificatifs consultables, avis qui explique ses hypothèses | Champs existants mais aucune écriture applicative chiffrée retrouvée dans les recherches ciblées ; la vue ne sauvegarde que statut, commentaires et dates (`ctc_views.py:1282-1286`). Admin Django présent (`apps/validation/admin.py:32-37`) | La voie admin est une alternative technique, pas le parcours métier du poste ; l'examen chiffré se fait hors de ce formulaire |
| Matrice économique — Manuel CTC §6.3 p.14 | Saisie/lecture structurée des hypothèses et unités | Ancien widget : un textarea, aucune entrée de montant/taux/durée (`matrice_impacts_eco_env.html:16-19`) | INDISPONIBLE dans l'UI étudiée ; forme minimale de matrice À ARBITRER |
| Coût cycle de vie présenté comme calculé — aide du modèle | Formule et périmètre documentés, résultat reproductible | Aucune écriture ni formule retrouvée pour `lifecycle_cost_usd` hors modèle/admin/lecture Pilotage (`models.py:102`) | Écart produit CODE ; un calcul automatique n'est pas une exigence institutionnelle établie |
| Avis motivé, relecture après refus — Guide G09 p.34 | Motif enregistré et résultat retrouvable, correction explicitement autorisée | Motif facultatif ; décision sort de la file PENDING/ASSIGNED/IN_REVIEW (`ctc_views.py:467,1283`) | Risque d'avis vide et reprise non guidée ; les traces génériques ne sont pas absentes |
| Justificatif rattaché à cet examen | Pièce liée à la décision, si exigée | Pas de relation fichier dans `EconomicReview` (`models.py:91-105`) ; les pièces générales du dossier existent ailleurs | À ARBITRER : le guide exige de vérifier les sources, sans imposer un nouveau type de pièce d'examen |

## 5. Problèmes d'interface

- CODE : l'ancien widget économique partagé contient bien Accepter/Refuser et un libellé adapté au sous-rôle, mais il est **orphelin de la composition actuelle**. L'ancien rapport « en-tête éco-environnemental visible pour l'économiste » n'est donc pas transposable sans capture.
- CODE : le lien de l'assignation ouvre le lecteur ; l'ancre `widget-eco-env` reste dans les métadonnées (`web/ctc_views.py:122,634-635`) sans composant décisionnel actif retrouvé.
- CODE : le widget Pilotage n'affiche le montant que s'il est vrai (`widget_validation_financiere.html:16`) ; un coût 0 serait masqué comme une absence. P3 potentiel, NON TESTÉ et sens économique de 0 À ARBITRER.
- NON TESTÉ : lisibilité, mobile, thèmes, accessibilité, messages réels et performances perceptibles. Aucun défaut visuel n'est affirmé sur simple lecture de classe CSS.

## 6. Bugs et incohérences

| Identifiant | Comportement / reproduction à réaliser sur instance fictive | Preuve | Gravité / confiance / niveau |
|---|---|---|---|
| A09-01 | Attribuer un examen économique, ouvrir le dashboard puis l'assignation : le seul chemin retrouvé mène au lecteur sans décision, alors que l'API existe | `ctc_views.py:618-638`, `assignations_view.html:81-85`, ancien widget non inclus par le shell/dashboard | P1, moyen, CODE ; impact UI à confirmer navigateur |
| A09-02 | POST APPROVED ou REJECTED sans feedback, tous coûts nuls : le code accepte et peut satisfaire la complétude économique | `ctc_views.py:1279-1287`, `models.py:98-105`, `governance/models.py:884` | P2, élevé sur l'analyse, CODE ; NON TESTÉ. L'avis motivé est attendu par G09 ; obligation de tout chiffrer à préciser |
| A09-03 | Refuser l'examen : il quitte la file d'assignations ; aucun écran de résultat/reprise économique retrouvé dans le parcours | `ctc_views.py:467,618-638`, lecteur sans présentation d'examen économique | P2, moyen, CODE ; vérifier les voies de relecture et de correction avant de déclarer un blocage absolu |
| A09-04 | Pendant MULTI_REVIEW, envoyer deux décisions successives : aucune garde de statut ou révision n'interdit de remplacer statut et notes | `ctc_views.py:1274-1286` | P2, moyen, CODE ; politique de réexamen À ARBITRER. Les anciennes notes sont conservables par AuditTextChange, donc aucune « perte générale » affirmée |
| A09-05 | Comparer champ « coût total calculé » et action applicative : aucune formule/saisie chiffrée raccordée retrouvée | `models.py:102`, `ctc_views.py:1282-1286`, widget Pilotage ligne16 | P2, élevé, CODE ; méthode attendue À ARBITRER |

Autre réserve CODE : le service d'initialisation peut créer un examen sans expert si aucun membre éligible n'existe (`ctc_views.py:168-180`). Un nouvel appel peut compléter cette attribution, donc « blocage définitif sans remède » serait excessif. L'alerte/réattribution via interface n'a pas été vérifiée.

## 7. Permissions

- CODE : POST réservé à `economiste_foner`, examen attribué au même expert, processus en MULTI_REVIEW ; gel →423, rôle erroné →403, examen d'autrui →404, décision invalide →400 (`ctc_views.py:1257-1281`). Ce sont des interdictions légitimes.
- CODE : le drapeau d'affichage partagé `can_eco_env_matrix` n'accorde pas le droit de décider un examen écologique : la configuration serveur exige son rôle spécifique (`ctc_views.py:325,1251-1253`). Pas de confusion de permissions démontrée entre les deux examens.
- Faux positif écarté : attribuer au premier membre ECONOMIST d'une institution autre que FONER **ne retire pas** son sous-rôle dans le mapping courant (`ctc_views.py:64`). L'ancien diagnostic fondé sur un acronyme obligatoire est incorrect.
- CODE : pas de garde explicite de circuit LEGACY dans cette vue ; audit automatique exclut non-LEGACY (`ctc_audit.py:52-54`). Un scénario hybride doit être testé avant de conclure qu'un dossier Phoenix officiel est modifiable par cette voie.
- À ARBITRER : la synthèse Pilotage lit tous les examens, sous une capacité financière dédiée (`pilotage_views.py:967-970`, `pilotage/dashboard.html:491`). La supervision globale peut être voulue ; l'absence de filtre par expert n'est pas en soi une fuite démontrée.

## 8. Expérience utilisateur

La file et le lecteur permettent de découvrir un dossier attribué, mais les moyens retrouvés n'offrent pas un parcours professionnel complet hypothèses → avis → décision → relecture. Le serveur enregistre une conclusion binaire sans imposer la motivation attendue, ni donner accès aux champs chiffrés du modèle. La disponibilité des pièces générales et des traces transversales réduit les absences, sans remplacer une fiche d'évaluation économique.

| Cas professionnel | Lecture et résultat attendu à vérifier | Niveau |
|---|---|---|
| Normal | Dossier attribué en MULTI_REVIEW, notes motivées, APPROVED ; vérifier statut/dates/auteur et relecture | NON TESTÉ ; chemin serveur CODE |
| Incomplet | Hypothèses et notes absentes : motif attendu selon G09 ; serveur n'impose pas la complétude | NON TESTÉ ; prédiction CODE A09-02 |
| Non autorisé | Autre rôle ou examen d'autrui → refus sans écriture | NON TESTÉ ; gardes CODE |
| Erreur plausible | Décision inconnue ou phase INDUSTRIAL →400 ; distinguer refus prévu et bug | NON TESTÉ ; gardes CODE |
| Retour/correction | REJECTED puis correction motivée : retrouver l'examen, contrôler ancienne/nouvelle décision et autorité de réouverture | NON TESTÉ ; file et API dissociées CODE |

## 9. Recommandations sans correction

1. Rétablir un accès décisionnel depuis l'assignation et un écran de relecture ; recetter ce raccord avant de conclure à la disponibilité métier.
2. Exiger une motivation au moins pour le refus ; définir les conditions de complétude avant approbation avec le métier, sans imposer arbitrairement une formule.
3. Présenter les champs économiques déjà existants avec unités et sources ; préciser si l'évaluation est par km, pour un linéaire donné ou pour un ouvrage, puis approuver la méthode de calcul éventuelle.
4. Définir réouverture, correction, notification et historique lisible ; distinguer cette vue métier des traces AuditLog/AuditTextChange déjà présentes.
5. Tester rôle/assignation/phase/gel, avis vide, révision de décision et absence de titulaire ; vérifier le circuit Phoenix séparément.
6. Vérifier les permissions de la synthèse Pilotage selon les mandats financiers réels, sans restreindre par défaut une supervision autorisée.

## 10. Verdict individuel

**Partiellement fonctionnel.**

Le modèle, l'attribution, les contrôles serveur et l'effet de l'acceptation économique sur le circuit existent (CODE). Le parcours UI décisionnel actuel n'a pas été retrouvé, les hypothèses chiffrées ne sont pas raccordées à la vue de décision, la motivation n'est pas obligatoire et la reprise/relecture métier reste incomplète. Cela ne prouve pas que tous les éléments sont absents de la plateforme : admin, documents généraux, audit des notes et synthèse de rapports existent.

Limites : aucun test autonome, aucun rendu navigateur, aucune donnée de production inspectée ; aucune disponibilité Flutter, notification externe ou performance certifiée. Les cinq scénarios ci-dessus restent NON TESTÉ par cet auditeur. Les résultats centralisés du directeur peuvent compléter ce verdict en consolidation sans transformer rétroactivement cette lecture en exécution de l'agent.
