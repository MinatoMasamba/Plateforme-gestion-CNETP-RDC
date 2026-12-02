# Audit des 15 améliorations CNE-ITP

## 1. Périmètre, méthode et conclusion exécutive

**Révision auditée :** branche `main`, commit `581276c90f5955261e48f10f209a201ea7bc2882`.

**Périmètre imposé pour la présente révision :** uniquement les quatre derniers commits de `main` :

1. `244694ce` — simulation et alignements P0 ;
2. `cb687393` — notifications GT, courriel de profil expert, animation ;
3. `a37d7d2b` — rapport documentaire ;
4. `581276c9` — vote de réunion lié à une norme et téléchargements.

La comparaison couvre donc `e28cb9d3..581276c9` (44 fichiers). Les branches distantes plus anciennes et les rapports antérieurs ne servent pas de preuve d’intégration dans `main`.

**Réponse à la question finale :** aucune des quinze demandes n’est démontrée comme une fonction complète de bout en bout avec interface, backend, habilitations, historique et tests concluants **uniquement grâce aux quatre derniers commits**. Les quatre commits ont toutefois intégré plusieurs briques réellement opérationnelles, principalement pour l’inscription avec affectation initiale, l’espace de travail expert, les réunions/votes/PV, les notifications, les téléchargements et la simulation.

Les fonctions **partielles ou déjà préexistantes mais encore incomplètes** sont les points 01 à 04, 06, 08 à 12 et 15. Les points 05, 07 et 13 sont **absents** du périmètre fonctionnel vérifié. Le point 14 reste **À PRÉCISER**. Aucun point ne reçoit ici le statut `IMPLÉMENTÉ`, car aucun ne satisfait simultanément toutes les conditions imposées : accès utilisateur, contrôle serveur, approbation, audit, cas limites et tests concluants.

**Essais isolés effectués :**

- Tests propres aux quatre commits, base de test Django recréée : **30 réussis**.
- Lot fonctionnel ciblé initial : **54 réussis**.
- Lot élargi d’habilitations, profils et supervision : **102 réussis, 3 échecs reproductibles**.
- Aucun essai de vente ni paiement réel n’a été effectué.

La configuration de test redirige les médias et paquets vers `/tmp/cnetp_test` et neutralise les fournisseurs externes (`config/settings_test.py:10-56`, `scripts/run_checks.sh:18-27`). Les tests E2E live ne sont pas compris.

Commandes reproductibles principales :

```bash
scripts/run_checks.sh test --create-db \
  apps/experts/test_registration_ctm.py \
  tests/test_expert_admissions_api.py \
  apps/meetings/test_pv_pdf.py \
  apps/meetings/test_reunion_vote_norme.py \
  tests/test_norms/test_working_group_notifications.py \
  apps/simulation/tests.py
```

Les trois défauts élargis ont été relancés séparément avec `--create-db` et restent reproductibles.

## 2. Tableau complet de vérification

| N° | Amélioration | État actuel | Interface | Backend | Tests | Priorité | Preuves |
|---|---|---|---|---|---|---|---|
| 01 | Changement SC/GT | **PARTIEL** | Inscription persiste CTM/GT; écran de choix d’organisation existe; pas de bouton de transfert avec approbation | Affectation atomique à l’inscription; modification d’affiliation LEGACY séparée; absence de workflow ancien→nouveau avec approbation | Inscription : réussi; transfert : aucun test; profil organisation : 1 échec lié | P1 | `web/forms.py:558-599`; `apps/experts/test_registration_ctm.py:39-86`; `apps/governance/models.py:97-109`; `api/v1/experts/views.py:330-375` |
| 02 | Historique des changements | **PARTIEL** | Journal Phoenix consultable; pas de vue utilisateur complète des mouvements LEGACY | ST v3 conserve dates/effectif/source et un journal; `Affectation` LEGACY n’a pas de dates de fin et peut être recréé | Migration Phoenix couverte; transfert LEGACY non couvert | P1 | `apps/governance/phoenix_models.py:228-280`; `apps/governance/phoenix_expert_migration.py:369-405`; `web/organisation_views.py:74-120` |
| 03 | Travail des experts | **PARTIEL** | Éditeur, versions, vote, ressources, notifications, réunions et téléchargement accessibles | Création/version notifie le GT; vote de réunion appliqué à la norme; PV PDF généré; tâches/validation/retours incomplets comme parcours unifié | 30 tests de la fenêtre réussis; E2E global non démontré | P1 | `apps/norms/notifications.py:45-119`; `apps/meetings/services/votes.py:1-88`; `api/v1/meetings/views.py:392-420`; `templates/app/app.html:1153-1292`; `templates/ctc/app/components/drive_view.html:100-360` |
| 04 | Codification | **PARTIEL** | Référence saisissable/créable; aucun assistant de nomenclature officiel | `reference_number` unique; pas de générateur canonique SC/tome/GT/version ni réservation concurrente métier | Unicité modèle couverte indirectement; aucune recette de nomenclature | P1 | `apps/norms/models.py:42-53`; `apps/governance/phoenix_workflow.py:76-95`; `web/phoenix_forms.py:133-157` |
| 05 | Adoption intégrale/partielle | **ABSENT** | Aucun formulaire distinguant les deux procédures | Seulement le statut `ADOPTED`; aucune portée, disposition retenue/adaptée/exclue, pièce ou validation spécifique | Aucun test d’adoption partielle/intégrale | P1 | `apps/norms/models.py:71-101`; `api/v1/norms/views.py:339-350` |
| 06 | Révisions et annexes | **PARTIEL** | Comparaison/version/historique et amendements utilisables; annexes source incomplètes | Versions numérotées et immuables; amendements; texte source et découpe d’annexes; absence de dossier complet d’adaptation d’une norme adoptée | Diff et amendements testés; libellé manuscrit reste indéfini | P1 | `apps/norms/models.py:222-314`; `apps/amendments/models.py:7-40`; `tests/test_norme_diff.py:1-21` |
| 07 | Vente des normes | **ABSENT** | Aucun catalogue commercial de normes ni commande/panier | Paiements de cotisation et App Store logiciel existent, mais sans prix/commande/droit de téléchargement de norme acheté | Tests App Store/paiements ne valident pas une vente de normes | P1 | `apps/payments/models.py:74-75`; `apps/appstore/models.py:51-68`; `apps/appstore/services.py:112-123,249-303` |
| 08 | Simulations | **PARTIEL** | `/simulation/`, historique, solo, équipe, session, étapes, clôture et réinitialisation | Données dédiées; permissions de session et rôle facilitateur; scénario textuel, pas chaîne SC/GT/norme/réunion/CTC/CP complète ni DB de production séparée | 10 tests du module dans les 30 réussis | P1 | `apps/simulation/urls.py:8-18`; `apps/simulation/models.py:16-197`; `apps/simulation/services.py:48-171`; `apps/simulation/tests.py:51-147` |
| 09 | Nouvelle numérotation CTC | **PARTIEL** | Création Phoenix demande une référence; pas d’écran « attribuer/confirmer » une codification officielle | Unicité DB et versions préservées; pas de code provisoire/final, réserve, nomenclature ni historique dédié des références | Tests Phoenix de création/conflit réussis; nomenclature non testable | P1 | `apps/governance/phoenix_workflow.py:76-125`; `apps/norms/models.py:42`; `api/v2/organisation.py:115-146` |
| 10 | Profils expert/CTC | **PARTIEL** | Profil, annuaire CTC, CV, mise à jour d’organisation et courriel d’acceptation | Identité/structure/spécialités/affectations/mandats/audit séparés; espace CTC différent; mise à jour profil/organisation présente | Fiche CTC réussie; `test_expert_can_classify_existing_group` échoue 400 au lieu de 302 | P1 | `apps/experts/models.py:38-119`; `web/expert_organisation_views.py:44-149`; `tests/test_ctc_expert_detail.py:32-69`; `tests/test_expert_organisation_update.py:29-50` |
| 11 | Blocages au niveau CTC | **PARTIEL** | Circuit Phoenix affiche transitions; supervision CTM ancienne redirigée | Pièces requises, motif, référence, quorum, idempotence, retour et reprise sont contrôlés; registre exhaustif de causes et reprise LEGACY incomplet | 54 tests ciblés Phoenix réussissent; test supervision CTM échoue 302 au lieu de 200 | P1 | `apps/governance/phoenix_workflow.py:165-250`; `apps/governance/models.py:739-875`; `web/pilotage_views.py:1680-1704`; `tests/test_supervision_history.py:72-96` |
| 12 | Historique des normes par expert | **PARTIEL** | Détail CTC donne versions/contributions; pas de portefeuille expert dédié complet | Auteur de version et commentaires traçables; création, rédaction, contribution, import, validation et périodes ne sont pas un même registre longitudinal | Fiche expert réussie; tests de couverture du portefeuille inexistants | P2 | `apps/norms/models.py:222-244`; `web/ctc_experts.py:79-126`; `tests/test_ctc_expert_detail.py:32-41` |
| 13 | Expert indépendant | **ABSENT** | Aucune expérience dédiée | Structure obligatoire; statuts `PENDING/ACTIVE/...`, sans statut d’indépendance, accréditation ou contrôle de renouvellement | Aucun test | P2 | `apps/experts/models.py:38-68` |
| 14 | Référence externe | **À PRÉCISER** | Google Drive documenté; aucune intégration ISO automatique | Le besoin manuscrit n’est pas fiable; aucune source/outil nommé ne peut être confirmé dans les quatre commits | Aucun test de l’intégration à identifier | P1 | `docs/ctc_settings_integrations.md:7-20`; `docs/ctc_settings_integrations.md:26-39` |
| 15 | ACGT | **PARTIEL** | Des libellés de veille/origine existent dans les référentiels ST | Les mandats et actions sont contrôlés génériquement; aucune fonction ACGT exclusive couvrant veille, examen ISO, contribution et validation | Tests de permissions génériques; aucun test ACGT de bout en bout | P1 | `apps/governance/st_matrix.py:39`; `apps/governance/phoenix_reference.json:50-51`; `apps/governance/st_permissions.py:5-45` |

## 3. Fonctionnalités déjà opérationnelles

Les quatre commits apportent surtout des briques testées, pas encore des améliorations complètes :

- **Affectation initiale à l’inscription :** CTM choisi persisté sur `Expert`; CTM+GT crée une `Affectation` dans une transaction atomique (`web/forms.py:558-599`). Les trois scénarios de l’inscription passent.
- **Admission :** l’acceptation envoie un courriel pointant vers la mise à jour du profil; le test dédié passe (`tests/test_expert_admissions_api.py:96-120`).
- **Notifications de norme par GT :** les membres actifs du WG reçoivent une notification web/email lors d’une création ou nouvelle version (`apps/norms/notifications.py:45-119`).
- **Travail de l’expert :** l’éditeur peut ouvrir des documents, créer une version, voter et accéder aux téléchargements (`templates/app/app.html:1153-1292`, `templates/ctc/app/components/drive_view.html:100-360`).
- **Réunion liée à une norme :** `Reunion.norme` est renseigné explicitement ou résolu sans ambiguïté; les votes sont recopiés dans `NormeVote`, puis la majorité peut promouvoir la norme (`apps/meetings/services/votes.py:18-88`).
- **PV PDF :** la clôture calcule la présence, applique les votes et génère le PV; l’accès `generate_pv` reste réservé au coordinateur CTC (`api/v1/meetings/views.py:392-420`).
- **Simulation :** sessions solo/équipe, historique, salle, progression, facilitateur, clôture et réinitialisation existent dans leurs modèles dédiés; routes et tests passent (`apps/simulation/urls.py:8-18`, `apps/simulation/models.py:16-197`, `apps/simulation/tests.py:51-147`).

## 4. Fonctionnalités partielles

Les points 01 à 04, 06, 08 à 12 et 15 sont partiels. Les lacunes principales sont :

- transfert SC/GT sans demande, approbation et historique unifié ;
- journal d’affectation uniquement robuste dans Phoenix, incomplet dans LEGACY ;
- espace expert non unifié entre tâches, consignes, contributions, retours, réunions et validation ;
- unicité des références sans générateur ni nomenclature institutionnelle ;
- révisions/versions sans dossier complet d’adaptation et annexes versionnées ;
- simulation textuelle ne reproduisant pas toute la chaîne ;
- numérotation CTC saisie au lieu d’être attribuée/confirmée ;
- profils multiples sans parcours entièrement concluant ;
- blocages Phoenix protégés, mais causes/arbitrages/reprises non normalisés partout ;
- suivi expert-norme incomplet et ACGT seulement représentée dans des référentiels/matrices.

## 5. Interfaces sans backend

Dans les quatre commits, aucune interface principale ne s’est révélée comme une coquille totalement sans backend. Deux écrans sont cependant trompeurs s’ils sont présentés comme des parcours complets :

- les étapes et animations de simulation constituent un exercice pédagogique, pas les opérations métier réelles (`apps/simulation/services.py:141-171`) ;
- l’éditeur/Drive permet de consulter ou télécharger une norme, mais ne constitue ni un achat ni un droit commercial (`templates/ctc/app/components/drive_view.html:100-360`).

## 6. Fonctions backend sans interface

- Les rattachements, mandats, décisions Phoenix et migrations disposent d’une structure backend riche, mais aucun écran unifié ne présente le transfert d’un expert avec approbation.
- `AffectationSousCommission` conserve source, période et statut, sans vue utilisateur exhaustive (`apps/governance/phoenix_models.py:228-280`).
- Les contrôles de transition Phoenix exigent pièces, motif, référence et quorum sans tableau de résolution exhaustif des blocages (`apps/governance/phoenix_workflow.py:165-250`).
- L’App Store permet une distribution logicielle publiée, sans équivalent commercial pour les normes (`apps/appstore/services.py:249-303`).

## 7. Fonctionnalités absentes

- **05 — Adoption intégrale ou partielle :** aucun type d’adoption, aucun périmètre de clauses retenues/adaptées/exclues, aucune preuve et aucun circuit propre.
- **07 — Vente des normes :** aucun prix normatif, panier, commande, paiement lié à un produit normatif, entitlement ou justificatif transactionnel.
- **13 — Expert indépendant :** structure obligatoire et statut d’activité uniquement; aucune qualification indépendante/accréditée, validation, preuve ou révocation.

## 8. Points nécessitant une clarification

- **06 :** la formulation manuscrite des « indices, modifications ou éléments d’une norme d’adoption » doit être confirmée avec une copie lisible.
- **09 :** confirmer la nomenclature officielle, l’autorité d’attribution, le format provisoire/final et l’usage des indices de révision.
- **13 :** décider institutionnellement si « indépendant » est un statut de structure, d’activité, de contrat ou d’accréditation.
- **14 :** le nom manuscrit de l’outil/service externe est indéterminé. La synchronisation ISO est explicitement non disponible; Google Drive est documenté mais ne correspond pas forcément au besoin (`docs/ctc_settings_integrations.md:7-20`).
- **15 :** faire valider officiellement les responsabilités ACGT, leur rôle CTC et l’étendue de la veille/examen ISO.
- **01 :** préciser qui initie, approuve et notifie une nouvelle affectation, et l’effet sur les travaux, votes et notifications en cours.
- **07 :** aucune activation de vente sans règles de droit de diffusion, tarification, fiscalité, comptabilité et preuve de paiement.

## 9. Matrice des habilitations et de l’audit

| Point | Qui voit ? | Qui exécute ? | Qui approuve ? | Qui consulte le résultat ? | Événement enregistré |
|---|---|---|---|---|---|
| 01 | Expert connecté; pilotes selon écran | Inscription par nouvel expert; modification LEGACY/administration selon route | Chef SC/CTM seulement pour admission; approbateur de transfert non défini | Expert, responsables; vue unifiée absente | CTM/profil accepté et affectation créée; transfert non journalisé comme tel |
| 02 | Responsables Phoenix; couverture LEGACY limitée | Migration/mise à jour administrative | Autorité du lot ST v3; absent pour chaque mouvement LEGACY | Équipes habilitées | `JournalMigration` avant/après/motif/acteur pour Phoenix |
| 03 | Membres authentifiés selon norme/GT | Expert affecté/CTC selon action; coordinateur CTC pour PV | Selon workflow Phoenix/LEGACY | GT/CTC; notifications vers destinataires | Versions, votes, PV, notifications; journal complet non uniformisé |
| 04 | Utilisateurs autorisés sur le dossier | Créateur/CTC saisissant la référence | Autorité de confirmation non définie | Lecteurs du dossier | Référence conservée; pas d’événement de codification dédié |
| 05 | Non disponible | Non disponible | Non défini | Non disponible | Non disponible |
| 06 | Membres autorisés sur norme | Expert propose/modifie selon API; CTC change statut | CTC selon statut; pas de validation complète d’adaptation | Auteurs/lecteurs habilités | Versions, changements, votes d’amendement |
| 07 | Public/instructeur pour App Store seulement | Administration App Store uniquement | Règle commerciale non existante | Non applicable aux normes | AppDownloadEvent seulement pour logiciels |
| 08 | Connecté, puis participant/staff | Participant; facilitateur démarre/clôture | Facilitateur | Historique du participant/staff | `SimulationAction`, datation; reset supprime puis consigne |
| 09 | Dossiers accessibles dans mandat | Mandat autorisé `document.creer` | Autorité de codification non séparée | Lecteurs autorisés du dossier | Création/version/transition journalisées; changement de référence dédié absent |
| 10 | Intéressé, staff/CTC et vue publique restreinte | Expert ou staff selon endpoint | Vérification administrative/CTC selon profil | CTC et expert; restrictions à confirmer | Événements profil; accepter/rejeter et courriel |
| 11 | Mandats ST/CTC/pilotage | Porteurs du mandat et action; examen indépendant protégé | Quorum/transition définie dans Phoenix | Habilités; supervision imparfaite | Décision, état, votes, quorum, motif, notification |
| 12 | CTC et auteur; portefeuille expert incomplet | Auteur version/commentaire/import | CTC pour validation | CTC; expert partiellement | Versions/commentaires; pas de registre de contribution unique |
| 13 | Aucun statut distinct | Non disponible | Institution non définie | Non disponible | Non disponible |
| 14 | Administration selon service | IT/service activé, si le service existe | Autorité/licence à définir | Habilités CTC | Drive journalise les tentatives; source ISO absente |
| 15 | Référentiels accessibles selon mandats généraux | Porteur de mandat ST/CTC | Autorité du circuit, sans rôle ACGT dédié | Lecteurs habilités | Journal générique/transition; pas d’événement métier ACGT |

Les rôles ne sont pas équivalents entre circuits. `Norme.circuit_version` distingue `LEGACY` et `PHOENIX` (`apps/norms/models.py:52`); les codes `ST-V3-*` sont évalués dans `apps/governance/st_permissions.py:27-45`. Un identifiant numérique ou un intitulé ne doit jamais être réutilisé par supposition dans un autre circuit.

## 10. Erreurs et risques identifiés

### Risques fonctionnels

1. **Profil/affectation expert en échec :** `test_expert_can_classify_existing_group` renvoie 400 alors que le scénario attendu est une redirection 302 (`tests/test_expert_organisation_update.py:29-50`).
2. **Isolation inter-version d’organisation non stable :** `test_president_management_does_not_allow_cross_version_edits_or_suspended_profiles` reçoit 200 au lieu de 404. `current_organisation_version()` choisit la dernière version proposée/validée, ce qui peut faire basculer implicitement le périmètre (`apps/governance/phoenix_runtime.py:11-27`; `tests/test_organisation_management.py:78-93`).
3. **Console CTM remplacée par une redirection :** le détail CTM redirige toujours vers l’espace d’organisation, alors qu’un test attend des graphes et journaux CTM filtrés (`web/pilotage_views.py:1680-1704`; `tests/test_supervision_history.py:72-96`).
4. **Notifications non bloquantes :** le module intercepte toutes les erreurs de notification après un enregistrement métier. C’est cohérent pour ne pas casser la norme, mais l’échec doit être supervisé; l’exception n’est que journalisée (`apps/norms/notifications.py:112-119`).
5. **Tests de simulation insuffisants pour l’isolement réel :** les modèles sont dédiés mais restent dans la même base Django; aucun test ne prouve l’invariance des objets officiels après un exercice.
6. **Codification insuffisante :** `unique=True` empêche un doublon exact, mais ne garantit ni nomenclature, ni réservation atomique, ni doublon sémantique, ni code provisoire/final.
7. **Risque de surinterprétation de l’audit :** l’existence d’un `AuditLog`, d’un journal Phoenix ou d’un historique de version ne prouve pas que chaque flux écrit bien dans ce journal.

### Identité visuelle

Les quatre commits ajoutent un logo splash (`templates/static/img/logo-cne-itp-splash.png`) et une animation qui l’affiche (`templates/static/app/animation_ouverture_CNE_ITP.html:3`). L’image est utilisée, mais les actifs principaux sont souvent rendus avec `object-cover` ou `BoxFit.cover` dans des cadres carrés/arrondis (`templates/composants/logo_block.html:8-9`, `flutter_app/lib/features/ctc/widgets/ctc_topbar.dart:93-94`). Cela peut rogner les marges ou altérer la lecture de logos officiels non carrés.

**Conclusion visuelle :** utilisation largement cohérente, responsive par dimensions/CSS, mais aucune certification de l’actif officiel, de ses proportions intrinsèques ou de sa lisibilité sur tous appareils n’a été fournie. Ne pas modifier l’actif sans autorisation.

## 11. Plan de développement recommandé

Le plan détaillé, avec modules, dépendances, permissions, tests et critères d’acceptation, est fourni dans `PLAN_IMPLEMENTATION_15_AMELIORATIONS.md`.

La séquence recommandée est :

1. corriger les trois tests d’habilitation/périmètre qui échouent ;
2. définir et stabiliser la sélection explicite de version d’organisation ;
3. terminer transfert + historique et codification ;
4. compléter adoption/révision, blocages et portefeuille expert ;
5. ouvrir vente, expert indépendant, outil externe et fonctions ACGT uniquement après décision institutionnelle.
