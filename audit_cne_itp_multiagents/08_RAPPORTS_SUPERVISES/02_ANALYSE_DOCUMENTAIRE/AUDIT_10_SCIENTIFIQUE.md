# AUDIT 10 — Conseiller scientifique INBTP

Audit du 23 novembre 2026, révision e610a29d. Inspection indépendante en lecture seule. Aucun test autonome, aucun rendu navigateur par cet auditeur. Les résultats **TESTÉ** ci-dessous proviennent exclusivement des sondes isolées exécutées par le directeur, dont le code et le journal ont été relus.

## 1. Identification

- Mission 10 ; sous-rôle historique `scientifique_inbtp` ; pôle historique Analyse et ingénierie documentaire.
- Résolution `SCIENTIFIC` → `scientifique_inbtp` dans `web/ctc_views.py:65`. L'acronyme de structure n'intervient pas dans cette entrée du mapping : ne pas attribuer à ce profil une dépendance à l'acronyme INBTP.
- Ce sous-rôle est distinct des 19 postes nominatifs ST v3 ; il n'apparaît dans cette matrice que dans `ROLE_POLES`, sous « expertise » (`apps/governance/st_matrix.py:39`). Aucun mandat n'est déduit d'un intitulé institutionnel Phoenix.
- Modules : `ScheduleReview`, `CTCMethodologyActionView`, assignations, lecteur CTC, ancien composant `methodologie_chronogramme.html`, audit CTC.

## 2. Mission professionnelle

Le Guide du formateur CNE-ITP V3 du 29/10/2026, fiche G10 p.35, demande de recevoir le projet et le volet scientifique attribué, vérifier assignation, phase, méthode, essais et hypothèses, produire un avis distinct et remettre le résultat au planificateur et à la coordination. Le titulaire peut refuser son volet sans remplacer la validation du planificateur. La relecture du résultat avant déclaration de fin fait partie de la fiche. Ces prescriptions pédagogiques ne prouvent ni une habilitation nominative ni une disponibilité de l'interface.

## 3. Fonctionnalités constatées

| Fonction | Qualification | Preuve et limite |
|---|---|---|
| Avis scientifique distinct de la planification | **CODE** | `apps/validation/models.py:118-134` : FK `scientist`, notes et statut propres ; complétude exige les deux APPROVED. |
| Attribution et notification | **CODE** | `web/ctc_views.py:193-221` : premier membre SCIENTIFIC par id, remplissage ultérieur si FK vide. Une FK déjà renseignée n'est pas réattribuée ici. |
| File des examens en attente | **CODE** | `web/ctc_views.py:450-469` : assignation à l'expert et statut PENDING/ASSIGNED/IN_REVIEW ; dossiers décidés exclus. |
| Lecture du projet, versions, commentaires et document GED associé à la version | **CODE** | `web/ctc_views.py:1608-1667`. L'existence de ces pièces génériques écarte l'affirmation d'une absence totale de documents consultables. |
| Enregistrement des notes et visa | **CODE** | `web/ctc_views.py:1207-1212` : branche scientifique vérifiant l'assignation ; aucun appel de cette route depuis un écran actuellement raccordé n'a été retrouvé. |
| Contrôle du gel, de l'authentification, de l'appartenance et du sous-rôle | **CODE** | `web/ctc_views.py:1168-1216` ; refus légitimes, non anomalies. |
| Effet commun des examens | **CODE** | `apps/governance/models.py:874-892` : tous les examens requis et les deux visas APPROVED permettent INDUSTRIAL. |
| Conservation des changements de notes | **CODE** | `apps/core/ctc_audit.py:19-29,109-140` : ScheduleReview suivi, notes anciennes/nouvelles dans AuditTextChange en contexte audité LEGACY. Ce n'est pas un historique métier directement raccordé au lecteur. |
| Statut scientifique COMPLETED accepté sans complétude | **TESTÉ** | Directeur : `06_PREUVES/RESULTATS_TESTS/sondes_audit.py:47-55`, journal `contre_verifications.log` : HTTP 200, `is_completed=False` malgré planificateur APPROVED. |
| Modification hors phase et drapeau périmé | **TESTÉ** | Directeur : `sondes_audit.py:36-45`, branche **planificateur** de la vue partagée : refus accepté après INDUSTRIAL, étape/flag inchangés. La branche scientifique hors phase est **NON TESTÉ**. |

## 4. Fonctionnalités manquantes

| Besoin / source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Enregistrer son avis depuis un parcours utilisable — G10 p.35 | Action scientifique accessible après lecture de l'assignation | **INDISPONIBLE** dans le raccordement UI étudié : l'ancien composant contient le formulaire (`methodologie_chronogramme.html:51-76`) mais aucune inclusion retrouvée ; assignation ouvre le lecteur (`ctc_views.py:633-635`, `assignations_view.html:81-85`). **CODE**, navigateur **NON TESTÉ**. | Une route serveur ne suffit pas pour le geste quotidien du titulaire. |
| Rouvrir son résultat — G10 p.35 | Avis et décision relisibles après visa/refus | File limitée aux non-décidés (`ctc_views.py:467`) ; lecteur n'injecte pas ScheduleReview (`:1659-1667`). **CODE**. | Difficile de relire et corriger son propre avis dans le parcours étudié. |
| Étayer essais et hypothèses — G10 p.35 | Références et preuves scientifiques rapprochées de l'avis | Notes libres seulement sur ScheduleReview (`models.py:127-130`), sans FK de pièce, version normative ou fiche de calcul. Des documents généraux existent dans le dossier. **CODE** ; forme structurée **À ARBITRER**. | La preuve de la méthode doit être décrite dans la note ou recherchée hors de l'avis. |
| Dates de revue exploitables — champs du modèle | Début/fin renseignés lors d'une prise en charge et clôture définies | Deux dates existent mais la branche scientifique ne les écrit pas (`ctc_views.py:1212`). **CODE**. | Mesure de durée propre au volet non établie. |

Aucun outil de calcul intégré ni modèle spécifique de protocole n'est imposé par une source officielle identifiée. Leur création serait une évolution **À ARBITRER**, pas une anomalie obligatoire inventée.

## 5. Problèmes d'interface

- **CODE** : le bouton « Apposer visa » existe dans un gabarit ancien (`templates/ctc/composants/methodologie_chronogramme.html:69-74`), mais ce composant n'est plus inclus par le tableau de bord courant. Ne pas le qualifier de **VISIBLE**.
- **CODE** : la priorité au `detail_url` dans `assignations_view.html:81-85` mène au lecteur et n'active pas l'ancre de l'ancien widget. Aucun formulaire de visa dans ce lecteur n'a été retrouvé.
- **CODE** : le menu historique de statuts comporte « Terminé » et « Approuvé » (`apps/validation/models.py:7-14`). Leur différence est opérationnelle, mais le formulaire ancien ne l'explique pas. Son affichage courant est **NON TESTÉ**.
- Téléphone, thèmes, lisibilité réelle, focus clavier et performances perceptibles : **NON TESTÉ** par cet auditeur. Une simple lecture HTML n'est pas une recette ergonomique.

## 6. Bugs et incohérences

| Identifiant | Comportement, reproduction et preuve | Gravité / confiance |
|---|---|---|
| A10-01 | **TESTÉ**, directeur : créer un examen scientifique avec planificateur APPROVED, envoyer `status=COMPLETED` à `/ctc/methodologie/<id>/`. HTTP 200 ; `is_completed=False` ; l'état COMPLETED est ensuite exclu de la file non décidée (`ctc_views.py:467`). Effet API prouvé, disparition réelle en navigateur **NON TESTÉ**. | P2, élevé |
| A10-02 | **CODE** : la branche scientifique ne vérifie ni phase MULTI_REVIEW ni circuit LEGACY (`ctc_views.py:1193-1220`). Reproduction proposée : modifier un visa scientifique après INDUSTRIAL, vérifier étape et flag. Le directeur a reproduit le défaut sur la branche planificateur de la même vue (`sondes_audit.py:36-45`), pas sur scientifique. `check_all_reviews` ne remet pas le flag à faux (`models.py:887-892`). | P1 pour cohérence du circuit partagé ; confiance élevé sur preuve planificateur, moyen sur reproduction scientifique attendue |
| A10-03 | **CODE** : parcours décisionnel non raccordé après refonte : ancien widget orphelin, assignation → lecteur sans écriture. Reproduction à réaliser : compte scientifique avec examen PENDING, ouvrir assignation, rechercher visa/refus. | P1, moyen ; preuve navigateur requise |
| A10-04 | **CODE** : notes vides acceptées (`ctc_views.py:1194,1210`) et aucun motif exigé au refus ; G10 p.35 demande contrôle des hypothèses et production d'un avis. Reproduction proposée : POST REJECTED sans notes. | P2, moyen ; besoin précis de motif obligatoire **À ARBITRER** |
| A10-05 | **CODE** : `review_start_date`, `review_end_date` et `updated_at` exclus de `update_fields` (`ctc_views.py:1212`). Reproduction proposée : enregistrer un visa et comparer les horodatages. L'audit séparé peut dater l'acte, sans renseigner les dates métier. | P3, élevé sur code |

Le Guide V3 D.2 p.8 affirme que la vue méthodologique exige la phase d'examens. Cette assertion documentaire contredit le code courant et la sonde partagée du directeur : défaut documentaire à corriger en parallèle du contrôle serveur, sans présenter le guide comme preuve de ce contrôle.

## 7. Permissions

- **CODE** : connexion exigée ; gel → 423 ; expert introuvable ou aucune adhésion/mandat → 403 ; sous-rôle différent → 403 (`ctc_views.py:1168-1216`).
- **CODE** : scientifique assigné exclusivement à sa branche ; il ne renseigne pas `planner_status`. Un autre scientifique non assigné reçoit 403 (`:1208-1209`). Ce refus est légitime et protège la séparation des deux volets.
- **CODE** : les six statuts du modèle planificateur sont employés pour valider aussi la branche scientifique (`:1197`) ; les jeux actuels sont identiques (`validation/models.py:122-123`).
- **CODE** : absence de contrôle explicite de phase/circuit sur l'écriture. Le middleware exclut les normes non LEGACY (`ctc_audit.py:52-54`) : une utilisation de la voie historique sur un dossier Phoenix créerait en plus une asymétrie de journalisation. Ce scénario reste **NON TESTÉ** et ne justifie aucun contournement.
- **À ARBITRER** : lecture historique sans filtre de phase sur URL directe : le lecteur applique `visible_processus` seulement si un mandat ST est trouvé (`ctc_views.py:1621-1629`). Ne pas qualifier de fuite sans politique de lecture démontrée.

## 8. Expérience utilisateur et cinq cas professionnels

| Cas | Évaluation et qualification |
|---|---|
| Normal | Lire le dossier et enregistrer APPROVED via la route existe **CODE** ; parcours complet de visa en interface **NON TESTÉ**, raccordement absent dans le code étudié. |
| Dossier incomplet | Absence d'examen → 404 ; absence de scientifique assigné → refus 403. Pièces scientifiques et hypothèses non exigées par cette vue. **CODE**, exécution de ce cas **NON TESTÉ**. |
| Opération non autorisée | Planificateur ne remplace pas scientifique et inversement ; autre titulaire non assigné refusé. **CODE**, exécution spécifique **NON TESTÉ**. |
| Erreur plausible | Confondre Terminé et Approuvé : effet scientifique **TESTÉ** par directeur, sans complétude malgré HTTP 200. |
| Retour/correction | REJECTED/COMPLETED exclus de la file ; POST ultérieur possible selon le code mais reprise UI non retrouvée. **CODE**, correction complète **NON TESTÉ**. |

Le poste possède un modèle d'avis et des contrôles d'identité, mais le geste professionnel courant n'est pas démontré. L'audit conserve les anciennes notes sous conditions LEGACY : parler de perte générale d'historique serait excessif. La lacune démontrable en lecture est leur absence dans le parcours de relecture étudié.

## 9. Recommandations sans correction

1. Raccorder un écran scientifique réel au dossier et à l'assignation, avec lecture des avis décidés et reprise encadrée ; recetter sur téléphone et bureau.
2. Encadrer l'écriture par étape/circuit et définir ce qui arrive à la complétude lors d'une révision après acceptation. Ne pas maintenir une transmission autorisée avec un visa invalidé.
3. Clarifier les statuts exposés ; réserver une décision finale explicite à APPROVED/REJECTED ou documenter la différence avec COMPLETED. Fournir une sortie visible pour les retours.
4. Définir le minimum d'avis motivé, les pièces nécessaires et le rapprochement avec la version examinée, sans inventer un droit ou une exigence institutionnelle.
5. Renseigner les dates métier, exposer l'historique d'audit pertinent sans données sensibles et corriger le passage D.2 du guide.
6. Contre-tester spécifiquement le scientifique hors phase, faux titulaire, gel, notes absentes, retour/correction et séparation scientifique/planification. Ne pas déduire leur réussite du seul test partagé planificateur.

## 10. Verdict individuel

**Partiellement fonctionnel.** La séparation des visas, l'assignation et la décision serveur existent **CODE**. Le statut scientifique « Terminé » sans complétude a été reproduit par le directeur (**TESTÉ**). Le raccordement UI du visa n'est plus retrouvé après la refonte, le contrôle de phase est absent dans le code et la reprise après refus n'est pas démontrée. Les références/preuves peuvent être décrites dans les notes et documents généraux, mais aucun rapprochement structuré à l'avis n'est établi.

Limites : aucun rendu navigateur par cet agent ; aucun test autonome ; la modification scientifique hors phase est encore **NON TESTÉ**, malgré reproduction sur la branche planificateur ; aucune parité Flutter, disponibilité réelle du titulaire, preuve de production ni scénario complet d'adoption/homologation n'est certifié.
