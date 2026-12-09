# AUDIT 08 — Responsable de planification (`planification_recons`)

Audit en lecture seule. Niveaux CODE / VISIBLE / TESTÉ (suites citées) / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 08, rôle CTC `PLANNER` → `planification_recons` (`web/ctc_views.py:63`). Espace attendu ST-P1 (planification et suivi).
- Aucun poste ST v3 ne porte `planification_recons` ; l'équivalent fonctionnel v3 est le poste 8 (`chef_planification`) / 9 (`suivi_indicateurs`) (`st_matrix.py:24-25`). `ROLE_POLES['planification_recons']='expertise'` (legacy) (`st_matrix.py:39`). **À ARBITRER**.
- Modules : `apps/governance/models.py` (`CTCProcessus`, `Tache`), `st_workday.py`, `st_status.py`, `st_spaces.py`, `st_permissions.py`, `web/ctc_views.py` (`ScheduleReview`/méthodologie ~1168-1243, retards ~807-810), `validation/models.py` (`ScheduleReview`), `methodologie_chronogramme.html`, `space_home.html`, `workday_module.html`.

## 2. Mission professionnelle
Méthodologie, chronogramme et échéances : suivi des jalons (prévu/réalisé), tâches, retards, dépendances, corrections/replanification.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Jalons réels horodatés (`mark_*`, `advance_to`) | `governance/models.py:751-804,844-903` | CODE |
| Statuts d'affichage (9 statuts) | `st_status.py:9-19,48-78` | CODE |
| Modèle `Tache` (due_date, status, progress, poids, `blocked_by` M2M) | `governance/models.py:588-721` | CODE |
| KPI retard/blocage | `st_workday.py:162-184,263-264` | CODE |
| Agrégateur « Mon travail du jour » (échéances) | `st_workday.py:162-192` ; `workday_module.html:66-87,124-135` | CODE/VISIBLE |
| Test : échéance J+1 remonte | `tests/test_st_space_isolation.py:96-102` | TESTÉ |
| Tableau de bord d'espace (KPI) | `st_workday.py:233-286` ; `space_home.html:29-50,139-152` | CODE/VISIBLE |
| Backend revue `ScheduleReview` + endpoint dédié | `validation/models.py:116-142` ; `ctc_views.py:1168-1243` | CODE |
| Attribution automatique + audit | `ctc_views.py:193-223` ; `ctc_audit.py:22,28` | CODE |
| Liste retards Coordination (≥14 j) | `ctc_views.py:807-810` ; `delays_view.html` | CODE/VISIBLE |

## 4. Fonctionnalités manquantes
| # | Fonction absente | Preuve | Niveau |
|---|---|---|---|
| M1 | Plan de travail ST-P1 (placeholder « Module à venir ») | `app.html:177-179` ; `space_module_placeholder.html` | INDISPONIBLE |
| M2 | Suivi des livrables (placeholder) | `app.html:180-182` | INDISPONIBLE |
| M3 | Pilotage/affectation des examens (placeholder) | `app.html:186-188` | INDISPONIBLE |
| M4 | Aucun chronogramme daté/jalon (ScheduleReview = statut + notes) | `validation/models.py:116-134` | CODE |
| M5 | Aucune replanification motivée/tracée | absent `st_spaces.py:96-102`, `st_workday.py` | INDISPONIBLE |
| M6 | Aucune vue retards ST-P1 ; `coordination_delays` réservé à ST | `ctc_views.py:807-810` ; `st_spaces.py:93` | CODE |
| M7 | Dépendances `blocked_by` non exploitées dans `process_status` | `st_status.py:37-55` ; `models.py:691-697` | CODE |
| M8 | Widget méthodologie non branché | `methodologie_chronogramme.html` (aucun include) | INDISPONIBLE |
| M9 | Validation finale chef pôle 1 non raccordée (409) | `ctc_views.py:1576-1580` | CODE |
| M10 | Aucun test méthodologie/planner | grep tests | NON TESTÉ |

## 5. Problèmes d'interface
- Écrans P1 « Module à venir » (`app.html:177-188`).
- Menu asymétrique chef/membre ST-P1 : poste 8 reçoit planning/deliverables/exams, poste 9 perd `planning`/`exams` (`st_spaces.py:96-102,159-162`).
- Lien mort `#widget-methodologie` (`ctc_views.py:123`) : ancre inexistante.
- Formulaire chronogramme orphelin (`app.html` n'inclut que permission_modal + agent_widget, `:299-300`).
- Aucune action corriger/replanifier dans les listes.

## 6. Bugs et incohérences
| ID | Gravité | Constat | Preuve | Confiance |
|---|---|---|---|---|
| B1 | P1 | Cœur de mission (plan/livrables/examens) en placeholder | `app.html:177-188` | Élevée |
| B2 | P1 | Pas de chronogramme daté/jalon | `validation/models.py:116-134` | Élevée |
| B3 | P1 | Formulaire de validation chronogramme non branché (template orphelin) | `methodologie_chronogramme.html` sans include | Élevée |
| B4 | P2 | Lien « Méthodologie » vers ancre inexistante | `ctc_views.py:123` | Élevée |
| B5 | P2 | Validation finale pôle 1 non raccordée (409) | `ctc_views.py:1576-1580` | Élevée |
| B6 | P2 | Retards calculés seulement pour la Coordination | `ctc_views.py:807-810` | Élevée |
| B7 | P2 | Statut « Bloquée » ignore `blocked_by` | `st_status.py:37-55` | Élevée |
| B8 | P2 | Périmètre asymétrique poste 8 (tout) vs 9 (ses tâches) | `st_permissions.py:34-44` | Élevée |
| B9 | P2 | Endpoint méthodologie sans garde d'étape ni contrôle de transition ; approbation possible avec notes vides | `ctc_views.py:1197-1212` vs `:1276-1277` | Moyenne |
| B10 | P3 | Config des tâches non atteignable depuis ST-P1 | `web/activity_views.py:398-420` | Moyenne |
| B11 | P3 | N+1 `process_status` | `st_workday.py:53-58` ; `st_status.py:37-45` | Moyenne |
| B12 | P3 | Instruction de production créable par tout membre CTC | `ctc_views.py:1716-1723` | Moyenne |
| B13 | P3 | Aucun test planification | grep tests | Élevée |

## 7. Permissions
Correct : vues du shell refusées hors liste blanche (`ctc_views.py:949-954`) ; `delays` refusé à ST-P1 ; action chronogramme vérifie l'assignation (`:1201-1212`) ; audit actif ; `st_can_follow` (P1) autorise l'enregistrement du rapport SC (`:1439-1450`).
Problèmes : aucune capacité serveur dédiée à la planification (pas de `st_can_plan`) ; `planification_recons` rattaché `expertise`, n'ouvre pas ST-P1 sans mandat ; instruction trop large (B12).

## 8. Expérience utilisateur
Arrivée correcte dans ST-P1 (dashboard, KPI, alertes), mais parcours métier stoppé : plan/livrables/examens en « Module à venir » ; lien méthodologie mort ; pas de replanification ni de dépendances ; asymétrie chef/membre. Bon point : aucune fausse donnée affichée.

## 9. Recommandations
1. Implémenter Plan de travail + Suivi des livrables (remplacer placeholders).
2. Créer un chronogramme daté (jalons, cible, réalisé, écart, responsable) rattaché à `ScheduleReview`/`CTCProcessus`.
3. Brancher le widget méthodologie et corriger l'ancre `#widget-methodologie`.
4. Ajouter une vue ST-P1 « Échéances et retards » (sur `due_date`) avec replanification motivée et tracée.
5. Exploiter `Tache.blocked_by` dans `process_status` et l'afficher.
6. Raccorder la validation finale pôle 1 ou retirer l'action.
7. Durcir `CTCMethodologyActionView` (étape MULTI_REVIEW, transitions, contenu minimal).
8. Trancher `planification_recons` ↔ postes 8/9 ; unifier menus chef/membre.
9. Contraindre la création d'instruction ; ajouter des tests.

## 10. Verdict individuel
**Partiellement fonctionnel (mission non livrée).** Le socle (jalons réels, modèle `Tache`, KPI, permissions de vue, audit) existe, mais les écrans clés ST-P1 sont des placeholders, le formulaire de chronogramme est orphelin, la validation finale renvoie 409 et aucun modèle de planning daté n'existe. Risque de confusion de rôle legacy/v3 élevé.
