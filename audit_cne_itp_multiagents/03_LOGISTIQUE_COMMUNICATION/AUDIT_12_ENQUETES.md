# AUDIT 12 — Responsable des enquêtes publiques (`responsable_enquetes`)

Rapport indépendant du 23 novembre 2026, révision de référence `e610a29d`. Inspection par le sous-agent 12 ; aucun test autonome ni rendu navigateur effectué par cet agent. Deux comportements sont **TESTÉ** par le directeur sur données fictives, avec scripts et résultats consultés. Les autres constats sont **CODE**, **NON TESTÉ**, **INDISPONIBLE** ou **À ARBITRER**. Le rapport préexistant, de provenance non attestée, n'est pas une preuve d'exécution de cet agent.

## 1. Identification

- Mission 12, poste historique responsable des enquêtes publiques, sous-rôle `responsable_enquetes`, rôle `ENQUIRY_MANAGER` (`web/ctc_views.py:69`). Pôle historique Logistique, communication et relations extérieures (`web/ctc_views.py:91`).
- Ce profil ne correspond pas automatiquement à un poste nominatif ST v3 : `POSTS` ne le contient pas ; `ROLE_POLES` l'ajoute comme alias `ST` (`apps/governance/st_matrix.py:16-40`). Les 19 sous-rôles historiques, les 19 postes ST v3 et les 24 postes institutionnels Phoenix restent trois référentiels distincts. L'absence d'un poste v3 n'est pas, à elle seule, un bug.
- Modules étudiés : `apps/public/models.py`, `api/v1/public/{views,serializers}.py`, `api/v1/permissions.py`, `apps/governance/phoenix_{models,workflow}.py`, `web/phoenix_views.py`, ancien composant `console_enquete_publique.html`, navigation CTC et pied de page public.
- L'enquête est hors des cinq étapes internes CTC ; une liste CTC vide pour ce rôle n'est donc pas une anomalie en soi (`web/ctc_views.py:434-447` ; Manuel CTC v1, chapitre du circuit, extraction `/tmp/audit_manuel_ctc.txt:275-322`).

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, fiche **G12, page 37**, prévoit de vérifier la version, la période, les destinataires et la provenance des observations, de préparer un registre et une synthèse des réponses, puis de remettre le résultat à la structure technique et à la coordination selon la procédure validée. La preuve pédagogique attendue comprend observation, réponse, état et pièce. Le guide précise qu'une opération logicielle ne doit être enseignée qu'après recette. Il n'accorde aucun pouvoir d'adoption à ce poste.

Le travail professionnel examiné est donc : recevoir, classer et conserver les contributions sans effacer leur provenance, préparer une réponse/synthèse, identifier les compléments et rendre compte. Les modalités de décision et le droit exact de modération restent à confronter aux habilitations institutionnelles explicites.

## 3. Fonctionnalités constatées

| Fonction | Qualification | Preuve et limite |
|---|---|---|
| Contribution publique avec proposant, organisation, titre, description, justification et statut | **CODE** | `apps/public/models.py:7-75` ; l'objet est lié à une norme, pas à une version ou à une enquête Phoenix. |
| Soumission dédiée contrôlant la phase `PUBLIC_INQUIRY` | **CODE** | `api/v1/public/views.py:54-77` ; contrôle de statut présent dans `submit_for_norm`, pas preuve d'un portail utilisateur. |
| Liste/détail, filtrage norme/statut, liste par norme et statistiques | **CODE** | `api/v1/public/views.py:25-52,93-145` ; lecture publique trop large, voir section 6. |
| Révision avec statut, notes, nom du réviseur et date | **CODE** | `api/v1/public/views.py:79-91` ; `serializers.py:50-63` ; `apps/public/models.py:90-96`. Aucune preuve d'un traitement depuis le rôle en navigateur. |
| Enquête Phoenix liée à une version, avec période et rapport documentaire | **CODE** | `apps/governance/phoenix_models.py:555-567` ; période et correspondance dossier/version/rapport validées par `clean`, déclenché par `PhoenixValidatedModel.save` (`:9-12`). |
| Enregistrement Phoenix avec habilitation `st.enquete`, révision et journal lié au mandat | **CODE** | `phoenix_workflow.py:252-261`, `web/phoenix_views.py:426,434-446`. Ne pas attribuer cette habilitation au responsable historique par simple correspondance. |
| Transition Phoenix conditionnée à une enquête terminée avec rapport quand la règle l'exige | **CODE** | `phoenix_workflow.py:194-198`. Cela ne contrôle pas le traitement de chaque contribution publique. |
| Formulaire et liste d'enquêtes dans le dossier Phoenix | **CODE** | `templates/pilotage/phoenix/dossier.html:9-10` ; gabarit lu, donc aucun **VISIBLE** revendiqué. |
| Modèle de rapport `S-ENQ` | **CODE** | `apps/reporting/catalog.py:69` ; son existence ne prouve ni accès effectif de ce rôle ni registre de contributions raccordé. |
| Lecture anonyme d'un courriel fictif dans le détail | **TESTÉ** — directeur | `06_PREUVES/RESULTATS_TESTS/sondes_audit.py`, `test_public_anonymous_exposes_synthetic_email` ; résultat HTTP 200 et champ retrouvé. Journal commun `contre_verifications.log`, 10 sondes réussies. |
| Création standard sur norme fictive `DRAFT` | **TESTÉ** — directeur | Même script, `test_public_standard_create_accepts_draft` ; HTTP 201 et contribution créée hors enquête. |

Les tests d'audit réussis ci-dessus confirment un comportement anormal ; ils ne signifient pas conformité. Aucune donnée réelle n'a été utilisée dans ces sondes.

## 4. Fonctionnalités manquantes

| Besoin et source | Attendu | Comportement actuel et preuve | Conséquence |
|---|---|---|---|
| Registre professionnel des contributions et réponses — G12 p.37 | Classer les observations, retrouver provenance, réponse, état et pièce | **INDISPONIBLE** dans la surface CTC étudiée : ancien composant sans inclusion retrouvée ; API proposant une contribution et `review_notes`, sans registre utilisateur raccordé (`api/v1/public/views.py:16-121`, `apps/public/models.py:21-75`). | Le travail peut être préparé hors plateforme, mais sa remise et sa relecture dans cet espace ne sont pas démontrées. |
| Consultation portant sur une version et une période identifiées — G12 p.37 | Relier chaque observation à l'objet effectivement soumis | **CODE** : `PublicAmendement.norme` seul ; aucune FK vers `NormeVersion` ou `EnquetePhoenix` (`apps/public/models.py:21-25`) ; seules les enquêtes Phoenix portent ces liens. | Impossible de rapprocher automatiquement une contribution de la version/campagne concernée. L'évolution de modèle exacte est **À ARBITRER**. |
| Réponse et synthèse — G12 p.37 | Conserver la réponse et la synthèse remise à la coordination | **CODE** : `review_notes` et catalogue `S-ENQ` existent, mais aucune liaison contribution → réponse publiée/notifiée/synthèse retrouvée dans les vues inspectées. | Pas de preuve d'une réponse effectivement remise au contributeur ni de sa couverture dans le rapport. Le canal de réponse officiel reste **À ARBITRER**. |
| Portail de soumission annoncé dans le site | Accéder à un formulaire public réel | **INDISPONIBLE** au lien étudié : `templates/base.html:155` pointe sur `#`. L'API existe ; ne pas dire que toute soumission est impossible. | Un visiteur utilisant ce lien n'atteint aucun parcours de soumission. |
| Ajout ultérieur d'un rapport à une enquête Phoenix existante | Compléter une enquête déjà enregistrée | **CODE** : formulaire « enregistrer une enquête ou son rapport » mais service `save_inquiry` effectue toujours `objects.create` (`phoenix_workflow.py:253-260`, gabarit dossier ligne 10). | Risque de deux enregistrements pour une même consultation ; cas réel **NON TESTÉ**, exigence de modification à préciser. |

Le besoin d'une grille de recevabilité, d'un anti-spam dédié ou de notifications automatiques ne devient pas une exigence officielle parce qu'un ancien écran le mentionne. Ces extensions sont **À ARBITRER** ; le produit signale explicitement l'absence de filtre anti-spam serveur (`parametres_module.html:72`).

## 5. Problèmes d'interface

- **CODE** : `console_enquete_publique.html:11-24,47-64` contient des compteurs et cinq avis fictifs, avec boutons sans formulaire ni traitement. Aucune inclusion de ce composant n'a été retrouvée dans les templates CTC actuels. L'ancien diagnostic « le responsable voit 247 avis fictifs » est donc écarté : aucun affichage réel de ces chiffres n'est démontré.
- **CODE** : `can_enquete_publique` est calculé (`web/ctc_views.py:335-336`) ; sa présence ne prouve ni un menu de traitement ni une action serveur.
- **CODE** : le lien public `#` est une promesse de navigation sans destination (`templates/base.html:155`). Son rendu et son clic restent **NON TESTÉ** par cet agent.
- **CODE** : le formulaire Phoenix traite la période et le rapport mais ne montre pas de contributions à modérer (`templates/pilotage/phoenix/dossier.html:9-10`). C'est un registre d'enquête, pas une console citoyenne complète.
- Responsive, thème, accessibilité clavier et performance perceptible : **NON TESTÉ** ; aucune conclusion visuelle n'est tirée de la seule lecture HTML.

## 6. Bugs et incohérences

| ID | Comportement, reproduction et preuve | Gravité / confiance | Qualification |
|---|---|---|---|
| A12-01 | Détail public sans connexion expose nom, courriel et organisation. Sur une contribution fictive, GET `/api/v1/public-amendments/<id>/` renvoie HTTP 200 avec courriel ; `views.py:25-27`, `serializers.py:37-42` ; sonde directeur précitée. `list` et `by_norm` utilisent aussi des serializers identifiants (`:11-16`), extension statique à vérifier dynamiquement. | P1 / élevé pour détail | **TESTÉ** détail ; **CODE** autres lectures |
| A12-02 | POST standard `/api/v1/public-amendments/` avec `norme` en `DRAFT` est accepté HTTP 201. Seule l'action dédiée contrôle la phase (`views.py:54-77`), tandis que `create` utilise le serializer générique. Sonde directeur confirme le contournement de règle. | P1 / élevé | **TESTÉ** |
| A12-03 | La file `pending_review` est déclarée `IsAuthenticated` sur le décorateur, mais `get_permissions()` personnalisé retombe sur `AllowAny` pour cette action (`views.py:25-30,111-121`). Préparer une contribution fictive PENDING, puis GET anonyme `/pending_review/`. L'exposition est prédite, pas exécutée par cet agent. À consolider avec A12-01 comme même famille de confidentialité. | P1 / élevé sur code, impact dynamique à confirmer | **CODE**, **NON TESTÉ** |
| A12-04 | Un réviseur autorisé peut fournir `reviewed_by` libre et accepter une décision sans motif, voire revenir à PENDING ; le serializer transmet le nom fourni et les valeurs au modèle (`serializers.py:50-63`, `models.py:90-96`). Reproduire sur une contribution fictive en envoyant un autre nom de réviseur et notes vides. L'identité affichée ne constitue pas une preuve du compte décideur. | P2 / élevé sur code | **CODE**, **NON TESTÉ** |
| A12-05 | La fenêtre réelle de consultation n'est pas vérifiée lors de `submit_for_norm`, et la contribution n'est pas rattachée à une enquête/version (`views.py:62-72`, `models.py:21-25`). Essayer une norme en PUBLIC_INQUIRY dont la période est close. Attendu précis selon procédure applicable **À ARBITRER**. | P2 / moyen | **CODE**, **NON TESTÉ**, **À ARBITRER** |
| A12-06 | `ModelViewSet` autorise modification/suppression à `IsCTCCoordinator` (`views.py:16,28-29`), sans journal de décision propre. `PublicAmendement` n'est pas dans `CTCAuditMiddleware.TRACKED_MODELS` (`apps/core/ctc_audit.py:19-26`). Essayer modification/suppression uniquement sur données fictives, en contrôlant le journal et la conservation de provenance. L'absence de trace globale hors mécanismes lus n'est pas affirmée. | P2 / moyen | **CODE**, **NON TESTÉ** |

Aucun P0 n'est démontré. Les deux P1 testés portent sur données fictives et sur le chemin exact documenté, pas sur une exploitation de données de production.

## 7. Permissions

- `review/update/partial_update/destroy` utilisent effectivement `IsAuthenticated` et `IsCTCCoordinator` car `get_permissions` les traite explicitement (`api/v1/public/views.py:25-30`). Le décorateur `review` seul n'est donc pas la règle complète.
- Quand `STAccessPolicy.enabled=True`, la permission exige un mandat courant dont le sous-rôle est principal ou adjoint ; `responsable_enquetes` n'est pas autorisé par ce chemin (`api/v1/permissions.py:22-34`). Quand la politique est désactivée, le seul flag `is_ctc_staff` suffit : un responsable historique doté de ce flag peut alors être autorisé. L'affirmation générale « ce rôle ne peut jamais modérer » est fausse.
- Le droit de modération à retenir est **À ARBITRER** entre le rôle métier décrit dans G12 et la politique active. Aucun élargissement de droits n'est proposé sans décision explicite.
- Phoenix utilise `st.enquete` avec mandat et révision ; contrôle serveur et cohérence du rapport présents (`phoenix_workflow.py:253-260`, `phoenix_models.py:563-567`). Le sous-rôle historique ne suffit pas à conférer cette action.
- Un refus d'adoption, d'action financière ou d'étape CTC non pertinente serait légitime pour ce rôle. L'enquête ne devient pas une sixième étape CTC.

## 8. Expérience utilisateur

La surface étudiée ne démontre pas de parcours quotidien complet recevoir → classer → répondre → synthétiser → relire. Un registre Phoenix et une API de contributions existent, mais ils ne constituent pas un même outil de modération par simple proximité de vocabulaire.

| Cas professionnel | Résultat et limite |
|---|---|
| Normal : contribution pendant une enquête, puis traitement et synthèse | **CODE** pour soumission dédiée et révision ; parcours complet **NON TESTÉ**. |
| Incomplet : observation sans titre ou description | Champs serializer requis identifiés **CODE** ; refus et message réel **NON TESTÉ**. |
| Interdit : tiers non habilité tente une révision | Permission serveur identifiée **CODE** ; essai 403 et préservation du contenu **NON TESTÉ**. La lecture anonyme identifiante a en revanche été **TESTÉ** par le directeur. |
| Erreur plausible : contribution envoyée par la route standard sur un brouillon | **TESTÉ** par le directeur : HTTP 201, anomalie A12-02. |
| Retour/correction : contribution hors objet ou incomplète, provenance conservée et réponse préparée | Statuts/notes existent **CODE**, mais circuit de complément, réponse et relecture depuis le poste **NON TESTÉ** ; aucune suppression d'une observation n'a été effectuée. |

Le poste dispose de données de base, mais l'efficacité et l'utilisabilité de son activité quotidienne ne sont pas vérifiées. Aucun nom de contributeur réel ni identité institutionnelle n'est reproduit.

## 9. Recommandations sans correction

1. Traiter A12-01/A12-03 comme une même priorité de confidentialité : définir une projection publique limitée et une lecture interne effectivement autorisée ; tester chaque action du ViewSet, y compris `pending_review` et `by_norm`.
2. Unifier les validations de création pour toutes les routes ; contrôler la phase et, selon la procédure validée, la période et la version visées. Ne pas se limiter au formulaire public futur.
3. Dériver l'identité de décision du compte authentifié ; définir motif, transitions autorisées, corrections et journal de provenance. Clarifier les modifications/suppressions admissibles sans inventer un droit d'effacement.
4. Arbitrer le titulaire du pouvoir de modération dans chaque régime d'accès ; conserver une distinction explicite avec l'action Phoenix `st.enquete`.
5. Raccorder un registre professionnel de contributions/réponses/synthèse aux données réelles ; conserver l'ancien composant hors parcours tant qu'il n'est qu'une maquette. Donner une destination réelle au lien public ou corriger la promesse de navigation.
6. Vérifier en instance isolée : soumission normale/incomplète, refus hors période, matrice de droits, reprise après correction, consultation du rapport, rattachement à la bonne version et affichage mobile. Ajouter une sonde anonyme de `pending_review` et un contrôle d'identité du réviseur.

## 10. Verdict individuel

**Partiellement fonctionnel.**

Le modèle de contribution, les services API et un registre Phoenix versionné existent. L'enregistrement Phoenix possède des contrôles utiles de période, version, habilitation et révision. En revanche, le parcours métier G12 n'est pas démontré de bout en bout ; la modération n'a pas de surface utilisateur raccordée retrouvée dans le périmètre, et deux défauts importants de confidentialité et de contrôle de phase sont confirmés par les sondes du directeur.

Couverture réelle : inspection CODE des modules listés ; deux comportements TESTÉ par le directeur ; aucun test autonome ni rendu VISIBLE de cet agent. Le verdict ne prouve ni état de production, ni disponibilité de l'enquête complète, ni absence universelle d'une procédure externe. Les correspondances organisationnelles et le droit de modération restent À ARBITRER.
