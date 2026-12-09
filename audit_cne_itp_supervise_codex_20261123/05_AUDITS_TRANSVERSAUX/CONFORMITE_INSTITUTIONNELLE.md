# Mission transversale F — Conformité institutionnelle

Audit du 23 novembre 2026, révision e610a29d. Investigation indépendante du sous-agent `transverse_f`. Aucun test autonome, aucune écriture en base, aucun compte ni droit créé, aucun code applicatif modifié. Preuves de cette mission : **CODE**, sources documentaires lues et agrégats locaux en lecture seule fournis par le directeur. Aucun **VISIBLE** revendiqué. Les résultats dynamiques restent ceux du directeur.

## 1. Périmètre et règle de lecture

Comparer des nombres ne suffit pas à comparer des organisations. Un sous-rôle logiciel, un emplacement institutionnel, une personne, une adhésion historique, un mandat et une habilitation d’action sont des objets distincts. Le nombre d’organes ou de mandats dans une base locale ne prouve ni une nomination régulière ni une autorisation effective en production.

L’audit ne certifie pas juridiquement les actes institutionnels. Le guide pédagogique décrit une hiérarchie de sources ; son affirmation qu’un rapport est adopté n’est pas, dans cette mission, une nouvelle vérification de l’acte original signé.

## 2. Trois référentiels à conserver séparément

| Référentiel | Représentation constatée | Portée et limites |
|---|---|---|
| CTC historique | **CODE** : 19 sous-rôles, répartis 3 direction + 7 analyse + 4 logistique + 5 numérique (`web/ctc_views.py:87-98`). Résolution historique à partir de l’adhésion et, pour certains rôles, de l’acronyme. | Ce sont des profils de capacité/navigation ; pas 19 nominations. Les descriptions historiques de 20 postes ou six postes numériques ne se transposent pas en 20 sous-rôles dérivés. |
| Matrice ST v3 | **CODE** : 19 postes nominatifs `ST-V3-01..19`, coordination `ST` et quatre pôles `ST-P1..P4` ; plusieurs postes partagent un sous-rôle (`st_matrix.py:6-40`). | Référence datée du 31/10/2026, citant le communiqué003 du24/10. Les rôles et nombres ne sont pas ceux des 19 missions historiques. `prepare_matrix` prépare une organisation SUSPENDED et aucun compte/mandat (`:44-68`). Les noms ne sont pas reproduits ici. |
| Catalogue institutionnel Phoenix | **CODE/document** : 24 postes ST = 4 coordination + 5 pôles×4, et 22 postes COPIL (`REFERENTIEL_PHOENIX.md:3-7,40-80`). | Catalogue de conception proposé du13/10/2026, explicitement sans nomination/activation ; quinze fonctions de collaborateurs restent à confirmer. Les codes sont proposés, pas des identifiants officiels ni des PK actuelles. |

`ROLE_POLES` contient aussi des alias de compatibilité absents de `POSTS` (`st_matrix.py:37-40`). Cela ne crée pas de poste ni de mandat Phoenix. L’absence de `veille_sg`, `liaison_fec`, `sig_ovd` ou `it_btc` parmi les19 postes ST v3 n’est donc pas automatiquement un bug ni une instruction de créer des comptes. Toute correspondance doit être décidée, datée et sourcée.

## 3. Sources effectivement consultées

| Source | Date/version | Périmètre | Fiabilité pour cet audit et règle vérifiable |
|---|---|---|---|
| `doc/formation/Manuel_formation_CTC_cycle_normes_v1.pdf` | 29/10/2026, v1, pp1-2 | Formation CTC, 19 sous-rôles, cinq étapes, circuit LEGACY | Document pédagogique daté ; pp1-2 excluent la formation Phoenix/Pilotage et rappellent les circuits distincts. Ne prouve pas disponibilité actuelle. Texte extrait `/tmp/audit_manuel_ctc.txt`. |
| `doc/formation/Guide_formateur_CNE_ITP_v3.pdf` | 29/10/2026, v3 | Préparation d’instance, responsabilités, exercices et réserves | Référence pédagogique, pas habilitation. C.1-C.2 pp6-7 hiérarchisent sources/propositions et séparent procédure institutionnelle et transitions codées ; D.2 p8 comporte un écart actuel décrit §7. Texte extrait `/tmp/audit_guide_v3.txt`. |
| `docs/migration_organisation/REFERENTIEL_PHOENIX.md` | 13/10/2026, catalogue proposé | 22 COPIL/24 ST, sept fiches SC | Fiable comme déclaration de conception ; ses lignes3-7 indiquent que la matrice PDF citée n’a pas été vérifiée directement. Aucun titulaire/droit à en déduire. |
| `docs/migration_organisation/IMPLEMENTATION_PHOENIX.md` | 14/10/2026 | État historique de reprise et déploiement | Rapport daté, non un état de production courant. Lignes9 et22 : 8 CTM/30 WG et organisation alors validée ; agrégats du 23/11 diffèrent. |
| `apps/governance/st_matrix.py` | Référentiel31/10/2026 | Matrice19 postes/capacités | **CODE** courant pour préparation et dérivation des capacités ; aucune preuve de la validité institutionnelle d’un titulaire ou de son compte. |
| `phoenix_runtime.py`, `phoenix_services.py`, `phoenix_rules.py`, `phoenix_workflow.py` | Révision e610a29d | Sélection organisation/ST, droits, décisions | **CODE** courant ; tests du directeur à consulter pour exécution. Règles détaillées §§5-6. |
| `06_PREUVES/LOGS_SANITISES/agregats_base_locale.json` | Extrait directeur23/11/2026, lecture seule | Comptages locaux anonymisés | Preuve de valeurs agrégées locales au moment du relevé ; pas preuve des acteurs, actes, périmètres, politique sélectionnée ou droits réellement utilisables. |

Les rapports d’orientation originaux et le manuel organisationnel de mai sont présents dans l’inventaire du directeur ; cette mission ne prétend pas avoir renouvelé leur analyse visuelle intégrale. Les règles de procédure attribuées à ces documents via le guide restent à rapprocher de l’acte officiel retenu lors de l’arbitrage.

## 4. Sept SC / trente-cinq GT et données historiques

Le Guide V3 C.5 p7 oppose explicitement huit CTM/38 groupes des captures historiques à la cible sept SC/35 GT. Les sept fiches du catalogue Phoenix sont des structures de préparation avec libellés/statuts et rattachements à confirmer (`REFERENTIEL_PHOENIX.md:82-104`) ; leur nombre ne donne pas un effectif total de personnes.

| Objet | Valeur locale relevée par le directeur | Interprétation admissible |
|---|---|---|
| CTM / WG historiques | 8 /38 | Tables historiques conservées ; ne pas les renommer automatiquement sept SC/35 GT. |
| SC par statut, toutes versions confondues | 7 PROPOSED et7 VALIDATED | Deux ensembles de lignes par versions/statuts possibles ; ne pas annoncer14SC institutionnelles actives. |
| Organisations par statut | 2 PROPOSED,1 SUSPENDED | Aucun ACTIVE/VALIDATED dans cet agrégat. Ne pas conclure quelle version ST est sélectionnée sans la politique. |
| Mandats par statut | 20 ACTIVE,2 ENDED | Le statut seul ne prouve ni dates valides, ni version courante, ni habilitation d’action, ni droit de production. |
| Normes / dossiers CTC | 35 normes LEGACY ;5processus à RECEPTION | Ce n’est pas un parcours Phoenix opérationnel ni une preuve de réalisation des objectifs normatifs. |
| GT cibles effectivement créés/validés | Non renseigné dans l’extrait | **NON TESTÉ** pour cet audit : ne pas certifier35GT actifs à partir de la cible documentaire. |

Le passage de30WG dans le rapport du14/10 à38WG dans le relevé actuel n’est pas, seul, une anomalie : dates et périmètres diffèrent. Les33normes mentionnées par le guide au29/10 ne doivent pas remplacer les35du relevé23/11.

## 5. Adhésion, mandat, habilitation et version effective

- **CODE** : `current_organisation_version` sélectionne ACTIVE, sinon la plus récente PROPOSED/VALIDATED (`phoenix_runtime.py:11-26`). Sélection d’affichage ne signifie pas autorisation d’écriture.
- **CODE** : `current_st_version` peut sélectionner la version d’une `STAccessPolicy` activée indépendamment de l’organisation générale (`:29-33` ; modèle `st_operations_models.py:7-10`). La valeur de cette politique n’est pas fournie par l’agrégat ; elle reste **NON TESTÉ** ici.
- **CODE** : `active_st_mandate` filtre personne/version/capacité/statut et dates (`phoenix_runtime.py:50-68`). Le contexte CTC accepte aussi un repli d’adhésion historique lorsqu’aucun mandat ST ne s’applique (`web/ctc_views.py:248-269`). Ce régime de compatibilité n’est pas l’habilitation d’action Phoenix.
- **CODE** : `has_organisation_action` contrôle utilisateur/expert actifs, mandat propre, acte/date, version, habilitation activée, référence de décision et périmètre/rattachement (`phoenix_services.py:112-151`). L’écriture Phoenix exige une version ACTIVE ; la consultation peut admettre ACTIVE/SUSPENDED/ARCHIVED. Une délégation ne vaut que si son origine demeure valide (`:134-138`).

Par conséquent : ni adhésion, ni structure d’origine, ni ressemblance d’intitulé, ni mandat marqué ACTIVE ne permet de déduire une habilitation Phoenix. Inversement, la coexistence LEGACY/ST v3 ne doit pas être présentée comme une migration institutionnelle achevée. Aucun octroi de droit n’est recommandé par déduction dans ce rapport.

## 6. Circuits et actes institutionnels distincts

Le manuel CTC v1 pp1-2 réserve son périmètre au LEGACY. Les cinq étapes CTC ne sont pas les actes d’adoption, homologation ou publication ; l’enquête publique n’est pas assimilable à l’une de ces cinq étapes.

**CODE** Phoenix : actions `document.adopter`, `document.homologuer`, `document.publier` distinctes (`phoenix_rules.py:19-30`). La décision lie mandat, version du document, séquence, pièce, quorum et révision (`phoenix_workflow.py:175-233`). Homologation exige ADOPTED, publication exige HOMOLOGATED (`:201-204`) ; la publication exige une pièce officielle dans la configuration (`phoenix_rules.py:64-65`). Les références et dates d’actes sont séparées (`phoenix_workflow.py:222-228`).

La réception Pilotage n’équivaut pas à l’adoption. Le guide E08 p20 exige de distinguer réception Président/Rapporteur, PV d’adoption, arrêté et publication. L’existence de ces règles ne prouve pas l’exécution complète de la procédure officielle : **NON TESTÉ** dans cette mission.

Le Guide C.2 p6 relève qu’une transition macro historique peut atteindre le Pilotage avant enquête. Cela ne démontre pas que l’enquête serait institutionnellement facultative ; le circuit applicable doit être établi avant de former ou d’autoriser des opérations officielles.

## 7. Écarts consolidables et arbitrages

| Repère | Qualification, preuve et conséquence | Gravité/confiance | Recommandation |
|---|---|---|---|
| CI-01 | Le Guide D.2 p8 dit que CTCMethodologyActionView exige la phase. Le code ne contrôle pas l’étape entre chargement de ScheduleReview et enregistrement (`ctc_views.py:1193-1220`). Les sondes du directeur reproduisent les modifications hors phase ; ce rapport ne les a pas relancées. Une consigne de formation trop affirmative peut masquer le défaut logiciel. | P2 documentaire, élevé ; défaut logiciel à consolider avec AC-08 sans doublon. | Corriger le contrôle logiciel et/ou sa description selon la règle retenue, puis recetter et réviser le guide. |
| CI-02 | Les comptes et statuts d’organisation décrits au14/10 et les chiffres du guide29/10 ne sont pas des valeurs courantes23/11. | P3 documentaire, élevé ; pas bug de données démontré. | Afficher date/base/périmètre sur tout compteur et tout état cité. |
| CI-03 |19 profils historiques,19postesST v3 et24postesPhoenix sont simultanément documentés, sans correspondance automatique officielle démontrée. | **À ARBITRER** ; élevé sur différence de référentiels, aucune gravité logicielle déduite. | Faire adopter une matrice explicite poste/rôle/mandat/action/périmètre/date, conserver les cas incertains en revue. |
| CI-04 | Politique ST sélectionnée et effectivité des20mandats locaux non établies par les agrégats. | **NON TESTÉ** ; ce n’est pas une anomalie démontrée. | Relever en lecture seule politique/version/dates/habilitations effectives avant toute conclusion d’accès opérationnel. |
| CI-05 | Ordre institutionnel de l’enquête, du contrôle COPIL et des actes finaux ne se déduit pas d’une transition macro autorisée. | **À ARBITRER** selon procédure et circuit ; pas conformité juridique certifiée. | Associer chaque transition à la procédure applicable, son acte requis et son acteur habilité. |

## 8. Verdict

**Partiellement fonctionnel** pour le périmètre institutionnel étudié. Le code distingue réellement les versions, mandats, habilitations et actes finaux Phoenix ; la matrice ST v3 est préparée sans activation implicite. Ces points sont compatibles avec une gouvernance de préservation et de confirmation explicite.

La conformité institutionnelle générale ne peut toutefois pas être certifiée : correspondances entre les trois référentiels à arbitrer, politique locale effective non relevée, procédure complète et actes originaux non recettés dans cette mission, et écart avéré entre le guide et la garde de phase méthodologique. Aucun nombre de postes ou de mandats ne remplace ces preuves.
