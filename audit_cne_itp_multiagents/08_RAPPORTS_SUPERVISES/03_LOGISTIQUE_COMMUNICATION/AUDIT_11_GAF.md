# AUDIT 11 — Gestionnaire administratif et financier (`gaf`)

Audit indépendant du 23 novembre 2026, révision e610a29d. Inspection **CODE** uniquement par cet agent ; aucun test autonome, aucune écriture métier ni correction. Aucun rendu navigateur observé : **VISIBLE** non obtenu. Les suites centralisées du directeur doivent être lues séparément.

## 1. Identification

- Mission 11, sous-rôle historique `gaf`, pôle historique Logistique, communication et relations extérieures (`web/ctc_views.py:68,91`).
- Matrice ST v3 : postes 15 et 16, pôle ST-P3 Juridique, administratif et financier ; ce ne sont ni les numéros des 19 missions ni une correspondance automatique aux 24 postes Phoenix (`apps/governance/st_matrix.py:31-32`). Aucun titulaire reproduit.
- Modules : Budget et comptabilité, cotisations/jetons, engagements/dépenses, états, API ST records/finance-summary, API payments, rapports ST et reporting institutionnel S-GAF.

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, G11 p.36, demande de vérifier origine et période des montants, distinguer démonstration/source réelle, écarter une dépense sans justification et préparer un état de besoins ou de contrôle ; il ne certifie des écritures que si le service est raccordé. Le Manuel CTC v1, §7.12 p.29, décrit budget, engagements, cotisations, jetons et export, tout en précisant que les montants de sa capture sont de démonstration.

Le code ST ajoute une préparation versionnée et un contrôle indépendant par le chef de pôle. Aucun plan comptable officiel, seuil de signature, procédure bancaire ou règle de clôture n'est déduit de cette description.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve |
|---|---|
| Préparer/réviser une écriture FINANCE, montant fini strictement positif avec deux décimales maximum, CDF/USD/EUR, ENGAGEMENT/DEPENSE, date, titre, source | **CODE** `apps/governance/st_operations.py:137-155,159-200` |
| Mandat actif et expert actif exigés ; gel bloque les écritures | **CODE** `st_operations.py:20-32` |
| Révision optimiste, verrou transactionnel, versions immuables | **CODE** `st_operations.py:159,166-170,193-199` ; `st_operations_models.py:28-56` |
| Confirmation indépendante réservée au chef du même pôle, commentaire obligatoire, une décision par version | **CODE** `st_operations.py:203-224` |
| JournalMigration conserve auteur et mandat pour préparation/confirmation | **CODE** `st_operations.py:227-230` |
| Totaux par devise/mouvement sur dernière révision confirmée ; agrégats historiques séparés et explicitement non vérifiés ST v3 | **CODE** `api/v1/st_views.py:131-151` |
| API cotisations/paiements/jetons, filtres de périmètre, confirmation et reçus existent réellement | **CODE** `api/v1/payments/views.py:27-61,138-195` ; `api/v1/payments/receipts.py` ; tests de référence `tests/test_payments_exports.py` (**NON TESTÉ** par cet agent) |
| Permission financière dédiée IsSTFinance : membres ST-P3 pour préparation/lecture, chefs pour confirmation/rejet/paiement/modifications sensibles | **CODE** `api/v1/permissions.py:37-54` ; ce contrôle existe, contrairement à l'extrait ancien transmis |
| Rapport institutionnel S-GAF, lignes liées à justificatif et journal d'ajout | **CODE** `apps/reporting/catalog.py:72`, `models.py:109-139`, `views.py:199-215` |
| Rédaction institutionnelle conditionnée à mandat et habilitation explicite datée, avec filtrage type de rapport | **CODE** `apps/reporting/services.py:24-58` ; ne découle pas du seul sous-rôle `gaf` |
| Tests existants de confirmation par chacun des co-chefs, montants invalides, synthèse réelle, refus de paiement par un simple membre | **CODE**, exécution **NON TESTÉ** ici : `tests/test_st_backend_operations.py:110-125,158-167,261-263` |

## 4. Fonctionnalités manquantes

| Besoin/source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Origine réelle des montants — Guide G11 p.36 | Source et période vérifiables dans le module | **CODE** : `financial_module.html:20-33` contient les valeurs littérales USD 47,200 / 12,850 / 3,400 ; aucune donnée de contexte, mention démonstration ou période | L'écran peut être pris pour une situation réelle. Ce gabarit est inclus par `app.html:240-242`, il n'est pas orphelin. Rendu **NON TESTÉ** ici |
| Saisie FINANCE exploitable — fonction backend existante | Formulaire relié aux écritures et confirmations | **INDISPONIBLE** dans le module examiné : boutons sans gestionnaire `financial_module.html:40-43,114-122` ; le seul formulaire ST records retrouvé dans les templates impose `kind='PTN'` (`ptn_view.html:85-90`) ; aucune consommation `finance-summary` retrouvée dans templates | Le GAF doit utiliser une API brute ou un autre outil ; présence d'un backend ne vaut pas parcours utilisable |
| Cotisations/jetons, engagements/dépenses, états — menus ST | Files et actions réelles | **CODE / INDISPONIBLE** : trois placeholders `app.html:192-199`, malgré APIs payments existantes | Modules de travail quotidiens non raccordés dans ce shell |
| Justificatif d'une écriture FINANCE — contrôle de pièces G11 | Liaison entre la pièce et l'écriture | **CODE** : STRecordRevision possède `source_reference`, mais aucun fichier/lien de pièce (`st_operations_models.py:41-53`). Des justificatifs existent ailleurs pour Paiement et FinancialLine, donc « aucun justificatif sur la plateforme » serait faux | La preuve d'une dépense ST ne se retrouve pas directement depuis cette écriture ; exigence exacte de liaison **À ARBITRER** |
| Rapport et export depuis le poste | Parcours identifié, droits explicites conservés | ST posts15/16 n'ajoutent pas `rapports` aux vues (`st_spaces.py:200-216`) ; reporting S-GAF existe sous habilitations distinctes, accès réel du titulaire **NON TESTÉ** | Difficulté de navigation ; aucune attribution implicite d'habilitation recommandée |

Un grand livre en partie double, une procédure d'annulation/contre-passation, un plan comptable et une clôture de période constituent des évolutions **À ARBITRER**, pas des exigences officielles inventées dans cet audit.

## 5. Problèmes d'interface

- **CODE** : le menu legacy `can_grand_livre` et celui des posts15/16 proposent réellement `financial` (`web/ctc_views.py:376-381`, `st_spaces.py:174-187`). Le module statique est donc raccordé au shell ; cela reste à observer en navigateur.
- **CODE** : « Nouvelle ligne », « Vérifier les cotisations », « Préparer les jetons », « Exporter l'état budgétaire » ne possèdent ni formulaire ni événement dans `financial_module.html:40-43,114-122`.
- **CODE** : le composant historique `grand_livre_comptable.html` n'est plus inclus par le dashboard refondu. L'ancien diagnostic « grand livre statique affiché à tout le pôle3 sur dashboard » est écarté faute de raccordement actuel retrouvé.
- **CODE** : Flutter affiche des tirets avec « Données financières à connecter », et non les montants Django (`flutter_app/lib/features/ctc/widgets/ctc_modules.dart:357-389`). Aucune parité de comportement n'est certifiée.
- Lisibilité, thème clair/sombre, accessibilité, téléphone et performance perceptible : **NON TESTÉ** par cet agent.

## 6. Bugs et incohérences

| Identifiant | Module et comportement | Reproduction à effectuer | Preuve/niveau | Gravité/confiance |
|---|---|---|---|---|
| A11-01 | Budget présenté avec montants et statuts littéraux, sans avertissement dans l'écran | Ouvrir Budget et comptabilité ; comparer plusieurs bases fictives ou absence de données | **CODE** `financial_module.html:20-33,55-73`, include actif `app.html:240-242` ; rendu **NON TESTÉ** | P1, élevé sur contenu ; exposition réelle à confirmer |
| A11-02 | Actions financières du module sans effet ni raccord aux APIs existantes | Cliquer Nouvelle ligne puis export sur compte fictif ; vérifier absence de requête/enregistrement | **CODE** `financial_module.html:40-43,114-122`, recherche appels `finance-summary` sans résultat templates | P1 pour travail métier, élevé sur code ; parcours **NON TESTÉ** |
| A11-03 | Trois entrées promises aboutissent à placeholders | Accéder contributions/expenses/statements avec droits appropriés | **CODE** `app.html:192-199` | P2, élevé ; fonctions manquantes annoncées, pas régression démontrée |
| A11-04 | FinancialLine contrôle négativité, quantité/coût et pièce, mais pas l'ordre payé/ordonnancé/liquidé/engagé/financement | Saisir une ligne fictive payée supérieure à engagée et soumettre | **CODE** `apps/reporting/forms.py:88-95`, `models.py:133-139` ; résultat **NON TESTÉ** | P2 potentiel, moyen ; règle exacte **À ARBITRER** avant correction |
| A11-05 | Reçu fondé sur dernier id+1 sans allocation atomique spécifique | Deux créations concurrentes sur base isolée PostgreSQL | **CODE** `apps/payments/models.py:91-97` ; concurrence **NON TESTÉ** | P3, moyen ; contrainte unique empêche un doublon mais peut provoquer échec |

La synthèse retient intentionnellement la dernière version confirmée même si une plus récente attend une décision (`st_views.py:136-145`). C'est documenté dans le code ; ce n'est pas automatiquement un bug. Son sens comptable doit être validé avec la gouvernance financière.

## 7. Permissions

- **CODE** : FINANCE réservé ST-P3, autre pôle refusé ; modification limitée à son propre pôle (`st_operations.py:174-183`). Lecture des membres non chefs limitée à leurs créations ; coordination et co-chefs ST-P3 ont une lecture plus large (`:123-134`).
- **CODE** : auto-confirmation interdite et révision déjà décidée rejetée (`:210-220`). Le refus pour le simple chargé GAF est légitime ; ne pas lui ouvrir le paiement définitif par commodité.
- **CODE** : IsSTFinance existe, contrairement au rapport transmis ; en ST actif il distingue membre/chef selon l'action. Hors politique ST, il utilise le régime legacy `IsCTCCoordinator` (`api/v1/permissions.py:37-54`). Les droits GAF legacy à APIs payments ne sont donc pas identiques à ceux d'un titulaire ST-P3.
- **CODE** : `finance-summary` lit les totaux du pôle, même si le membre ne voit que ses propres écritures via `visible_records`. Visibilité souhaitée des lignes des collègues **À ARBITRER**, sans conclure à une fuite.
- **CODE** : le reporting institutionnel S-GAF exige habilitation explicite datée ; le poste GAF seul ne suffit pas (`apps/reporting/services.py:24-58`). Un refus sans cette habilitation est légitime.
- Gel, droits par URL/API directe et accès aux justificatifs réels : **NON TESTÉ** par cet agent, à contrôler sur scénario synthétique.

## 8. Expérience utilisateur

L'écart principal est entre un backend réel et l'écran métier : le GAF dispose d'un module budgétaire complet en apparence, mais le code du module ne permet pas d'y préparer une écriture ni d'en contrôler l'origine. Le Guide G11 recommande justement d'identifier les sources et d'écarter les montants non justifiés. Les APIs payments et rapports rendent le bilan plus favorable que l'affirmation ancienne d'une absence totale, sans résoudre leur raccordement quotidien.

| Cas professionnel | Constat CODE | Exécution |
|---|---|---|
| Normal | FINANCE → révision → confirmation autre chef → synthèse ; cas existants dans tests | **NON TESTÉ** par cet agent |
| Incomplet | titre/source/montant/date/devise manquants refusés dans service | **NON TESTÉ** |
| Interdit | autre pôle, auto-confirmation, paiement par chargé non chef refusés | **NON TESTÉ** |
| Erreur plausible | révision obsolète produit conflit ; montants non finis et précision excessive refusés | **NON TESTÉ** |
| Retour/correction | décision REJECTED conservée ; nouvelle révision possible, ancienne version immuable ; nouvelle confirmation requise | **NON TESTÉ** |

## 9. Recommandations

1. Retirer les valeurs littérales du module actif ou les identifier explicitement comme démonstration ; brancher l'état sur des sources serveur datées et séparées par devise.
2. Raccorder saisie FINANCE, historique, retour/confirmation et synthèse ; conserver le contrôle indépendant côté serveur.
3. Relier cotisations, paiements, jetons et reçus aux APIs déjà présentes ; ne pas présenter ces services comme absents ni dupliquer leurs règles.
4. Définir la liaison exigée entre justificatif et écriture ; réutiliser les mécanismes de pièces protégées existants après arbitrage.
5. Rendre le chemin vers S-GAF/rapports explicite, en conservant les habilitations institutionnelles séparées ; ne pas attribuer automatiquement un droit depuis le libellé du rôle.
6. Faire valider les règles de cohérence des montants, annulation et période ; traiter le risque d'allocation de reçus avec un test de concurrence autorisé distinct.
7. Contre-vérifications prioritaires : `tests/test_st_backend_operations.py`, `tests/test_payments_exports.py`, `tests/test_reporting.py`, puis parcours navigateur GAF fictif et constat de source du budget.

## 10. Verdict individuel

**Partiellement fonctionnel.**

Le backend versionné, les confirmations indépendantes, la synthèse monétaire, les APIs payments et le reporting sous habilitation existent (**CODE**). L'écran budgétaire actif reste statique, ses actions ne sont pas raccordées et les sous-modules financiers sont annoncés à venir. Le parcours quotidien de GAF dans ce shell n'est donc pas suffisamment outillé en lecture du code. Aucune conclusion de fonctionnement vérifié, de donnée financière réelle ou de parité Flutter n'est formulée ; résultats des tests et captures du directeur à consolider séparément.
