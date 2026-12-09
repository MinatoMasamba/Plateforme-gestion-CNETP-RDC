# AUDIT 16 — Cartographe OVD (`sig_ovd`)

Audit indépendant du 23/11/2026 sur le code courant, en lecture seule. Ce rapport remplace les conclusions non attestées qui figuraient précédemment dans ce fichier. Aucun test ni rendu navigateur exécuté par cet auditeur : preuves **CODE**, **NON TESTÉ**, **INDISPONIBLE** et **À ARBITRER** seulement. Une lecture de gabarit n'est pas une preuve VISIBLE.

## 1. Identification

- Mission 16 ; cartographe OVD ; sous-rôle historique `sig_ovd`, pôle historique Bureau d'appui technique et numérique.
- Résolution historique `CARTOGRAPHER` + acronyme `OVD` → `sig_ovd`, sinon repli `sig_beau` ; acronyme mis en majuscules (`web/ctc_views.py:73-78,260-263`). Priorité d'un mandat ST actif sur le mapping historique (`web/ctc_views.py:132-146`).
- Comparaison : `sig_beau`, même famille historique, mais pièce et tâche pédagogique différentes.
- Trois référentiels distincts : 19 sous-rôles historiques, 19 postes nominatifs ST v3, référentiel Phoenix de 24 postes. `sig_ovd` est un alias de `ROLE_POLES` vers `expertise`, pas une ligne de `POSTS` ST v3 (`apps/governance/st_matrix.py:15-40`). Cette absence ne prouve pas une erreur institutionnelle et ne permet pas d'inventer un mandat.
- Modules examinés : `web/ctc_views.py`, `web/urls.py`, `api/v1/urls.py`, `api/v1/validation/views.py`, `apps/governance/models.py`, `admin.py`, `phoenix_admin.py`, `st_matrix.py`, `templates/ctc/app/`, composant `serveur_sig.html`, modèles/API documentaires génériques et références pédagogiques.

## 2. Mission professionnelle

Le Guide du formateur CNE-ITP V3, daté du 29/10/2026, G16 p.41, demande au profil OVD de contrôler le tracé urbain, la légende, la date de la couche et sa cohérence avec le dossier ; il produit une fiche et une réserve sur une couche vieillie. Le résultat est remis à la coordination et à l'exploitation habilitée. Le guide précise qu'aucune différence de droit avec BEAU n'est déduite de cet exercice et conditionne toute preuve de fichier/transition à un parcours démontré.

D.5 p.9 du même guide exige de distinguer une méthode de modèle et un vrai dépôt raccordé. Le Manuel CTC, 29/10/2026, §6.2 pp.13–14, décrit plus affirmativement un dépôt de couches et sa conservation. La documentation de navigation annonce également dépôt/consultation (`docs/NAVIGATION_CTC_WEB.md:254-260`). Ces deux descriptions doivent être confrontées à la réserve explicite du guide et au code actuel.

## 3. Fonctionnalités constatées

| Fonction | Niveau | Preuve et limite |
|---|---|---|
| Identifier le profil OVD et son pôle historique | CODE | `web/ctc_views.py:73-78,92,260-269` ; aucun essai de compte ici |
| Capacité calculée `can_upload_maps` pour OVD et BEAU | CODE | `web/ctc_views.py:344-353` ; ce booléen ne constitue pas un service de dépôt |
| File historique des dossiers à l'étape `GEOSPATIAL` | CODE | `web/ctc_views.py:416-445` ; mêmes étapes BEAU/OVD |
| Ouverture conditionnelle de l'étape SIG | CODE | `requires_sig`, défaut faux, et `mark_intake_validated` orientant vers `GEOSPATIAL` ou `MULTI_REVIEW` (`apps/governance/models.py:770-779,857-865`) |
| Méthode de clôture SIG | CODE | `mark_sig_completed` renseigne auteur/date, avance à `MULTI_REVIEW` (`apps/governance/models.py:867-872`) ; aucun appel applicatif trouvé dans `web/`, `api/`, `apps/`, `scripts/`, tests ou Flutter CTC |
| Restitution de l'horodatage et du besoin SIG | CODE | `api/v1/validation/views.py:146-165` ; lecture de l'état, pas une action de clôture |
| Lecture générique du dossier et de ses versions | CODE | lien Lire (`templates/ctc/app/components/dossiers_view.html:145-153`), lecteur (`web/ctc_views.py:1603-1639`) ; ce lecteur n'est pas un atelier SIG |
| Pièces génériques associables à une norme | CODE | `DocumentFile.file/norme/category` (`apps/documents/models.py:25-60`), API générique (`api/v1/documents/views.py:13-29`) ; ni preuve de formats géospatiaux acceptés, ni traitement de couches, ni preuve d'autorisation de dépôt OVD dans son interface |
| Dépôt, visualisation et résultat SIG spécialisés | INDISPONIBLE | pas d'écran SIG inclus, pas de route ou modèle de couche trouvé dans le périmètre examiné ; parcours réel NON TESTÉ |

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source / attendu | Comportement actuel et preuve | Conséquence |
|---|---|---|---|
| Ouvrir une couche et contrôler son tracé/date/légende | Guide G16 p.41 ; consultation déclarée par Manuel §6.2 et navigation | `serveur_sig.html:14-69` n'est qu'un composant sans carte connectée ; aucun include de ce composant dans les templates actuels ni conteneur SIG dans `app.html:138-287` | Travail cartographique réalisé hors de l'atelier applicatif ; exercice sur fiche prévu par le guide |
| Déposer une couche avec source, date, dossier et résultat contrôlable | Manuel §6.2 p.14 ; Guide D.5 conditionne la preuve à une recette | ancien composant sans formulaire, champ fichier ni action (`serveur_sig.html:74-93`) ; aucune route spécialisée trouvée dans `web/urls.py` et `api/v1/urls.py` | Aucun dépôt SIG spécialisé démontrable ; un fichier générique ne prouve pas une couche intégrée |
| Achever un traitement SIG requis et remettre le dossier aux examinateurs | Circuit déclaré par `CTCProcessus.STAGE_CHOICES` et Guide D.5 | méthode modèle présente, aucun appel web/API/Flutter trouvé ; actions de la table limitées à la réception et à Lire (`dossiers_view.html:145-199`) | Impasse applicative probable lorsqu'un dossier entre réellement en `GEOSPATIAL`, à reproduire isolément |
| Conserver fiche/réserve et lien vers la couche examinée | Guide G16 p.41 | champs spécialisés limités à `sig_completed_by/at` et `it_stored_at` (`models.py:774-780`) ; pas de registre d'avis/couche SIG trouvé | Contrôle métier et preuve de remise non structurés dans ce module ; canaux documentaires génériques à recetter séparément |
| Déterminer qui décide `requires_sig`, quand et pourquoi | Condition du modèle ; responsabilité précise non établie | champ éditable dans l'admin historique (`admin.py:392-394`), sans action métier dédiée trouvée | **À ARBITRER** : responsable, règle d'applicabilité et preuve de décision ; ne pas inventer une compétence du cartographe |

Les fonctions SIG indisponibles ne constituent pas toutes des régressions : le guide reconnaît déjà la limite et propose un exercice documentaire. Aucun historique de commit n'a été analysé pour attribuer une régression précise.

## 5. Problèmes d'interface

- **CODE** : navigation historique commune, sans entrée SIG (`web/ctc_views.py:363-412`) ; dashboard actuel inclus par `app.html:218` sans include de `serveur_sig.html`. Le composant ancien est **orphelin dans les templates recherchés**. Les boutons fictifs et couches de ce composant ne sont donc pas déclarés visibles dans l'application actuelle.
- **CODE** : table de dossiers offre Lire mais aucune action dédiée `GEOSPATIAL` (`dossiers_view.html:145-199`). Vérification navigateur d'un dossier SIG requis : **NON TESTÉ** par cet auditeur.
- **CODE** : Paramètres annonce explicitement que le SIG 3D est indisponible (`parametres_module.html:75-77`) ; cela ne renseigne pas l'utilisateur sur l'état du traitement 2D ou la remise d'une fiche.
- **NON TESTÉ** : responsive, contrastes, thèmes, performances et réactions de clics ; aucune appréciation visuelle positive ou négative n'est déduite du HTML seul.

## 6. Bugs et incohérences

| Identifiant | Module / comportement attendu | Observation et reproduction proposée | Preuve | Gravité / confiance |
|---|---|---|---|---|
| A16-01 | Circuit SIG : un dossier applicable doit pouvoir rejoindre les examens après contrôle | Sur instance fictive, valider l'entrée d'un dossier `requires_sig=True`, se connecter OVD, chercher la clôture. Prédiction CODE : file consultable mais aucune action applicative retrouvée. Scénario NON TESTÉ | `models.py:857-872`, `dossiers_view.html:145-199`, recherche des appelants de `mark_sig_completed` | P1 potentielle si SIG requis en exploitation ; confiance élevée sur absence d'appel dans le périmètre, moyenne sur blocage opérationnel non exécuté |
| A16-02 | Documentation : annoncer la disponibilité réelle du dépôt/consultation | Manuel §6.2 p.14 affirme un enregistrement ; navigation l'annonce ; Guide D.5 p.9 réserve la certification ; écran spécialisé non monté et ancien composant non raccordé | `NAVIGATION_CTC_WEB.md:260`, `serveur_sig.html:14-20,74-93`, `app.html:138-287` | P2 documentaire ; confiance élevée CODE/document |
| A16-03 | Identification d'un cartographe de structure inconnue | `CARTOGRAPHER` avec acronyme non reconnu est classé `sig_beau`, non comme rôle à vérifier. Reproduction de mapping à effectuer ; OVD correctement normalisé n'est pas concerné | `ctc_views.py:73-78,141-146,260-263` | P3 ; confiance élevée CODE ; politique de traitement des acronymes inconnus À ARBITRER |

Ne sont **pas** retenus comme anomalies : droits OVD/BEAU identiques (explicitement admis par G16), absence d'un poste ST v3 correspondant (référentiels distincts), absence d'ACL d'écriture SIG pour une route inexistante. Aucun P0 ni contournement de permission démontré.

## 7. Permissions

| Contrôle | `sig_ovd` | `sig_beau` | Preuve |
|---|---|---|---|
| Résolution historique | `CARTOGRAPHER` + OVD | `CARTOGRAPHER` + BEAU, et repli inconnu | `ctc_views.py:73-78` |
| `can_upload_maps`, `is_numerique`, `blocked_political` | mêmes capacités calculées | mêmes capacités calculées | `ctc_views.py:92,344-353` |
| Étapes de file historique | GEOSPATIAL | GEOSPATIAL | `ctc_views.py:421-422` |
| Valider l'introduction | refus serveur attendu, réservé aux coordonnateurs | idem | `ctc_views.py:1479-1481` ; refus légitime, NON TESTÉ ici |
| Dépôt / clôture spécialisée | aucune route retrouvée | idem | recherches web/API et appels de méthode ; aucune permission d'écriture effective à certifier |

La restriction de la file à `GEOSPATIAL` n'est pas automatiquement une ACL de lecture sur tout accès direct : le lecteur applique une visibilité de mandat lorsqu'un mandat ST existe, puis charge la norme ; le cas historique passe par l'adhésion (`ctc_views.py:1616-1634`). Périmètre de lecture inter-dossiers **À ARBITRER / NON TESTÉ**, à confronter à la mission transversale des permissions.

L'admin historique `CTCProcessusAdmin` hérite de `admin.ModelAdmin`, avec `current_stage`, `requires_sig` et marqueurs SIG modifiables selon les permissions Django (`apps/governance/admin.py:384-394`). Il n'est pas le `PhoenixReadOnlyAdmin` utilisé pour le référentiel Phoenix (`phoenix_admin.py:15-26`). Modifier manuellement ces champs n'est ni une action métier cartographe ni une preuve de contrôle SIG ; aucun essai admin n'a été effectué.

## 8. Expérience utilisateur

**CODE** : le profil peut être identifié et retrouver la file de dossiers SIG, mais aucun atelier de traitement ou de remise du résultat n'a été retrouvé. Le travail professionnel décrit par G16 peut être organisé sur fiches, comme le guide le prévoit, sans prétendre que la plateforme exécute l'intégration ou clôture le traitement.

| Cas professionnel | Résultat de l'audit | Exécution |
|---|---|---|
| Normal : dossier SIG et couche urbaine exploitable | file/lecture présentes CODE ; dépôt spécialisé et clôture non raccordés dans le périmètre | NON TESTÉ |
| Incomplet : source/date de couche manquante | fiche et réserve attendues par G16 ; pas de validation SIG structurée trouvée | NON TESTÉ |
| Interdit : OVD valide l'introduction à la place du coordonnateur | refus 403 attendu par contrôle serveur ; interdiction légitime | NON TESTÉ |
| Erreur plausible : couche vieillie ou légende discordante | cas pédagogique G16 ; absence de contrôle spatial automatisé ne constitue pas un bug si non exigé | NON TESTÉ |
| Retour/correction : nouvelle couche après réserve OVD | aucun cycle d'avis SIG/version de couche retrouvé ; dépôt documentaire générique ne prouve pas ce parcours | NON TESTÉ |

Lisibilité, accessibilité, temps de réponse, téléphone et mode sombre restent NON TESTÉ par cet auditeur. Les éventuelles captures centrales doivent être évaluées séparément avec leur périmètre.

## 9. Recommandations

1. Établir si des dossiers réels exigent le SIG et définir la procédure autorisée de contrôle/remise avant toute activation de ce passage ; recetter A16-01 sur un dossier fictif, sans modification manuelle d'un dossier officiel.
2. Aligner Manuel, navigation et interface sur la limite explicitée par le Guide D.5/G16 ; fournir un message clair de pratique sur fiche tant que le module n'est pas raccordé.
3. Si le module doit être livré, spécifier ensemble fichier/couche, source/date/coordonnées, dossier, version, auteur, réserve, stockage privé et action de clôture avec contrôle serveur du rôle, étape et prérequis. Ne pas confondre dépôt et décision de clôture.
4. Conserver les droits BEAU/OVD identiques tant qu'aucune règle institutionnelle ne justifie une différence ; distinguer les objets métier (emprise BEAU contre réseau urbain OVD) sans inventer d'habilitation.
5. Faire trancher le traitement d'un acronyme inconnu et la compétence pour fixer `requires_sig`. Ajouter ensuite les vérifications ciblées de mapping, refus d'introduction, conditions de clôture et retour/correction.

Aucune correction appliquée.

## 10. Verdict individuel

**Partiellement fonctionnel.** L'identification OVD, les capacités calculées, la file historique et la lecture du dossier existent au niveau CODE. Le cœur du traitement SIG applicatif — couche réellement déposée/consultée, résultat rattaché et clôture contrôlée — n'est pas raccordé dans le périmètre étudié. Un dossier ayant réellement besoin de cette étape présente une impasse applicative probable, non reproduite ici.

La distinction BEAU/OVD est cohérente comme distinction professionnelle ; aucune différence de droit n'est exigée par G16. L'exercice sur fiche reste la solution pédagogique documentée, sans certificat de disponibilité du service. Aucun parcours, contrôle de sécurité ou rendu n'a été exécuté par cet auditeur ; aucune production, base, configuration ou donnée réelle n'a été modifiée.
