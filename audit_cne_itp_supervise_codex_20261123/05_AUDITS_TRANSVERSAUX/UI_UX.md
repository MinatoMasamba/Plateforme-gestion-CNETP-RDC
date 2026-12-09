# Audit transversal C — Interface et expérience professionnelle

Révision examinée : `e610a29d`, 23 novembre 2026. Mission en lecture seule. Auditeur transversal C ; aucun test, compte, dossier, modification applicative ou envoi exécuté par cet auditeur. Les navigations synthétiques sont exécutées par le directeur et doivent être distinguées de cette inspection. Les anciens fichiers de `audit_cne_itp_multiagents/` appartiennent à une autre session et ne fondent pas la présente couverture.

## Couverture et méthode

**CODE** : shell `templates/ctc/app/app.html`, topbar, sidebar, dashboard, assignations, demandes, module financier, `templates/static/js/theme.js`, assemblage des assignations dans `web/ctc_views.py`. Les gabarits ont été confrontés à leurs inclusions : un composant non monté n'est pas une preuve visuelle.

**VISIBLE** : captures authentifiées `06_PREUVES/CAPTURES/01_coordonnateur_principal_desktop.png` (1440×1000) et `01_coordonnateur_principal_mobile.png` (390×844), personnellement ouvertes. Elles montrent un compte fictif et un dossier synthétique. L'écran est le dashboard historique du coordonnateur ; ce n'est pas un test des 19 postes nominatifs ST v3.

**NON TESTÉ** à cette étape : clavier et lecteur d'écran, contraste instrumenté, clic du menu mobile, bascule de thème, persistance après reconnexion, formulaires de décision, performances mesurées, pièces volumineuses, Flutter et parité avec Django. La campagne du directeur portant sur les 19 profils est recensée ci-dessous seulement une fois son manifeste final disponible. Une capture ne prouve pas qu'une opération métier s'est enregistrée.

## Ce qui fonctionne visuellement dans les vues ouvertes

- **VISIBLE** : identité institutionnelle, palette, titre de coordination, menu hiérarchisé, cartes de suivi et dossier synthétique immédiatement lisibles sur desktop. Les sections « Supervision », « Outils » et « Système » sont distinctes.
- **VISIBLE** : à 390 px, les cartes passent sur deux colonnes, les actions principales s'empilent et le menu latéral est remplacé par un bouton. Le titre et les chiffres sont lisibles ; aucune déformation majeure n'est constatée dans la capture ouverte. Le contenu sous la ligne de flottaison et son défilement restent **NON TESTÉ** par cet auditeur.
- **CODE** : shell à hauteur dynamique `100dvh`, contenu central défilant et compensation basse mobile (`app.html:62-73,129-136`). Ce code ne suffit pas à prouver tous les gestes de défilement.
- **CODE** : recherche globale avec label masqué, boutons de thème/menu avec noms accessibles, statut de notification en `aria-live`, navigation nommée et état courant (`topbar_module.html:17,37-42,49`, `sidebar_module.html:30,50,84-86`). La conformité complète d'accessibilité n'est pas certifiée.

## Anomalies et réserves consolidables

| ID | Observation et conséquence professionnelle | Preuve | Qualification | Gravité / confiance |
|---|---|---|---|---|
| UX-01 | Les assignations analytiques ouvrent un lecteur, tandis que les anciens formulaires ISO, écologie/économie, chronogramme/science, légistique et FEC ne sont plus inclus dans le shell/dashboard actuel. Le chemin « traiter mon examen » doit être recetté jusqu'à une décision enregistrée : la présence de la route serveur n'assure pas ce raccordement UI. | `web/ctc_views.py:618-638`, `assignations_view.html:81-85`, `dashboard_module.html:127`, `app.html:216-249` ; recherche des noms des anciens composants dans les inclusions actuelles. | **CODE** ; parcours jusqu'à décision **NON TESTÉ** par cet auditeur. | P1 potentiel, moyen pour l'impact opérationnel ; élevé pour le raccordement lu. À regrouper avec les audits des analystes et FEC. |
| UX-02 | Le module financier actif contient des montants littéraux présentés comme budget disponible/engagé et des lignes « Validé », sans avertissement de démonstration. Cela peut faire prendre une maquette pour une information comptable actuelle. | Inclusion `app.html:240-242` ; `financial_module.html:12-33,54-73`. | **CODE** ; écran financier spécifique **NON TESTÉ** ici tant qu'aucune capture de ce module n'est fournie. | P1, élevé sur le code. Ne pas confondre avec l'ancien grand livre devenu orphelin. |
| UX-03 | « Nouvelle ligne », « Vérifier les cotisations », « Préparer les jetons » et « Exporter l'état budgétaire » n'ont pas de formulaire, lien ou gestionnaire dans le module financier lu. Le backend financier existant n'est pas utilisable par ces contrôles. | `financial_module.html:40-43,114-122` ; aucun appel à `finance-summary` dans ce gabarit. | **CODE** ; clic réel **NON TESTÉ** ici. | P1/P2 selon le geste nécessaire, élevé sur le code ; à regrouper avec GAF. |
| UX-04 | Le sous-rôle technique brut apparaît sous « Mon poste, maintenant » (`coordonnateur_principal` dans le compte fictif). Il ne donne pas un intitulé professionnel français lisible. | Capture 01 desktop/mobile ; repli `dashboard_module.html:7-9`. | **VISIBLE**, **CODE**. | P3, élevé. |
| UX-05 | À moins de 768 px, le changement de thème et la cloche sont masqués dans la topbar. Le menu du compte lu ne propose que la déconnexion. Il faut vérifier un accès mobile alternatif avant de qualifier les notifications d'inaccessibles : leur vue est autorisée côté ST. | Capture 01 mobile ; `topbar_module.html:36-43,114-124`, `st_spaces.py:203`. | **VISIBLE** pour disparition topbar ; accessibilité alternative **NON TESTÉ**. | P2 potentiel pour notifications, P3 pour thème ; moyen. Ne pas conclure à une absence globale du service. |
| UX-06 | Le champ de recherche d'assignations n'a pas de label HTML ni `aria-label`, et son filtre de catégorie n'a pas de nom accessible explicite. Le placeholder seul est un repère fragile, notamment lorsqu'il disparaît pendant la saisie. | `assignations_view.html:12-30`. | **CODE** ; lecteur d'écran **NON TESTÉ**. | P2, moyen. |
| UX-07 | La demande de décision dispose d'un dialogue nommé, fermeture par Échap et retour du focus, mais aucune retenue du focus dans le dialogue n'est identifiée ; commentaire non `required` côté HTML malgré exigence serveur web. | `ctc_requests_module.html:6,13-22`. | **CODE** ; tabulation/formulaire **NON TESTÉ**. | P2 accessibilité potentiel, P3 validation tardive ; moyen. |

Les P1 de raccordement et de finance ne s'ajoutent pas une seconde fois aux anomalies des rôles concernés : ce sont les mêmes problèmes vus transversalement.

## Navigation, thèmes et design system

Le shell réutilise les composants et couleurs institutionnels. `theme.js:5-13,25-44` persiste le choix de thème et applique le mode préféré ; `16-21` met à jour les noms accessibles des contrôles. Ce sont des preuves **CODE**, et non un résultat de bascule clair/sombre. La capture claire seule ne permet pas de conclure sur le contraste sombre.

La sidebar possède une largeur réduite desktop, des boutons titrés et des états courants (`sidebar_module.html:3-19,24,82-119`). Le comportement mobile repose sur `toggleDock` (`140-145`) et la fermeture après choix (`135-138`). Les tests du directeur doivent vérifier l'ouverture, la fermeture, le retour à la page et le défilement ; le simple redimensionnement du viewport ne prouve pas ces gestes.

`switchView` contrôle les vues autorisées et revient vers l'accueil en cas de module non autorisé ou absent (`app.html:400-430`). Le refus d'un module extérieur au poste peut être légitime ; il faut distinguer ce refus d'un lien proposé à tort par l'interface. Une barrière JavaScript ne remplace pas les contrôles serveur audités dans PERMISSIONS.md.

## Faux positifs écartés

1. **Anciennes cartes SIG et enquête statique** : leurs fichiers existent, mais aucune inclusion actuelle n'a été retrouvée dans le dashboard. Ils ne sont pas qualifiés **VISIBLE** et leurs contrôles factices ne sont pas présentés comme des boutons actuels.
2. **Grand livre du dashboard** : l'ancien composant n'est pas monté dans le nouveau dashboard ; le problème financier retenu concerne le module `financial` effectivement inclus.
3. **Absence de réserves/historique partout** : l'espace juridique ST et la GED possèdent des circuits distincts ; l'ancien widget légistique ne décrit pas à lui seul tout le poste.
4. **Droits identiques BEAU/OVD ou absence de validation ISO SG** : aucune anomalie ergonomique ne justifie d'élargir ces permissions sans règle institutionnelle.
5. **Capture mobile lisible = parcours mobile validé** : seule la disposition des vues réellement ouvertes est constatée. Aucun parcours critique n'est certifié par un simple viewport.

## Vérifications complémentaires et recommandations

1. Recetter les liens d'assignation avec un examen fictif PENDING jusqu'à la décision et la relecture ; fournir un chemin visible de correction après refus, selon les droits métier.
2. Alimenter le module financier par les données autorisées réelles, ou rendre explicitement visible son indisponibilité ; raccorder ou désactiver les actions annoncées.
3. Remplacer le sous-rôle brut par un intitulé français de poste ; conserver les données de rôle dans les couches techniques.
4. Offrir une voie mobile explicite vers notifications et thème, puis contrôler le menu au clavier et la fermeture/gestion du focus.
5. Ajouter des noms accessibles aux filtres ; tester le parcours de décision sans souris, les erreurs de formulaire et le retour au champ concerné.
6. Contrôler clair/sombre sur desktop et téléphone, sans certifier Flutter à partir de Django ; mesurer les performances avant tout classement de lenteur.

## Verdict transversal

**Partiellement fonctionnel.** Les deux vues du coordonnateur réellement ouvertes sont lisibles et structurées ; le socle responsive et institutionnel existe. Les principales réserves portent sur le raccordement des gestes professionnels après la refonte, la vérité des données financières et l'accès mobile aux outils transversaux. Les parcours de décision, l'accessibilité complète, le thème sombre et la parité Flutter restent **NON TESTÉ** dans cette mission UI/UX jusqu'à preuves dynamiques complémentaires.

## Complément final du directeur — consolidation 25/11

La campagne est achevée : **19 profils historiques** ouverts sous identité fictive avec HTTP200 et URL/ctc/, desktop etmobile ; aucune erreurJS ni débordement horizontal détecté. Une seconde campagne a ouvert **sept postes ST v3** et un cas ACGT, avec bascule sombre sur les sept vues ST. Il ne s'agit pas de19postesST v3 recettés ni de parcours métier achevés.

Le directeur a inspecté les captures financières claire/sombre, le juridiqueST, les modulesComptes/Communication et des vuesmobiles, en complément des captures01 vues par l’auditeur. **VISIBLE/TESTÉ** : budget littéralGAF et clicNouvelleligne sans effet, modulesComptes etCommunication àvenir, assignationACGT verslecteur sans boutonAccepter dans le scénario. UX01 concerne un chemin réellement ouvert ; sa généralisation reste appuyée par leCODE, pas une décision complète pour touslesanalystes.

Preuves : `ui_19_roles.json`, `ui_focus.json`, `ui.xml`, `ui_focus.xml`, sous `06_PREUVES/RESULTATS_TESTS/` ;67 PNG dansCAPTURES. Les19accueils sont light ; les septfocusST ont une capturedark et leurmobileaprèsbascule. Le contrasteinstrumenté, persistanceàreconnexion, lecteur d’écran, gestescompletsmenuetdéfilement et paritéFlutter restentNON TESTÉ.

Les ongletsdujuridiqueST sont peu différenciés dans la capture ; il s’agit d’une réservevisuelle mineure, pas d’un blocagemétier démontré. Les anciennes restrictions provisoires de ce rapport sur l’absence du manifeste et l’absence totale de test sombre sont ainsi levées pour ces seuls scénarios.
