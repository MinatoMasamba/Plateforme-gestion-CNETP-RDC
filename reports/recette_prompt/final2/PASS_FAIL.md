# PASS / FAIL — recette visuelle des 5 espaces ST v3

Date : 31/10/2026
Base : copie `/tmp/five_spaces2.sqlite3` préparée depuis `db.sqlite3` (19 mandats ST v3).
Serveur : `runserver 127.0.0.1:1115`, code courant.
Captures : `reports/recette_prompt/final2/` (1440×900 et 390×844, clair et sombre).

## Verdict navigateur

- Postes parcourus : **19/19**
- Profils capturés : **38/38** (PC + mobile)
- Contrôles navigateur : **38 PASS / 0 FAIL**
- Contrôles couverts : espace d’arrivée, menu 5–7 entrées, 4 blocs du jour, colonne alertes/échéances,
  bandeau bas, absence de débordement, absence d’erreur JS/500, refus des modules hors poste (HTTP 403 + absence HTML).

## Verdict métier

| Espace | État | Commentaire |
|---|---|---|
| Coordination (ST) | PASS | Accueil, circuit, demandes, arbitrage, réunions, annuaire/audit opérationnels. |
| Pôle 2 (ST-P2) | PASS | Indexation, GED, registre PTN, consolidation raccordés à des données réelles. |
| Pôles 1, 3, 4 | PASS navigateur / modules à venir | Menus et accueils personnalisés ; les modules non développés affichent désormais explicitement **« Module à venir »**, sans donnée inventée. |

Modules encore en attente, conformes au périmètre de la première passe :
`planning`, `deliverables`, `exams`, `alerts`, `legal`, `contributions`,
`statements`, `expenses`, `accounts`, `backups`, `training`, `communication`,
`usagers`.

## Corrections de cette passe

1. Écran de module incomplet : ajout du badge explicite **« Module à venir »**.
2. Boutons de l’écran incomplet : padding et graisse corrigés pour éviter l’aspect « lien brut ».
3. Contrôle d’audit : test aligné sur la séparation « Audit croisé » / « Historique personnel »
   (les actions d’un autre périmètre restent masquées).
4. Nettoyage des espaces de fin de ligne de `prompt` pour le contrôle `git diff --check`.

## Vérifications statiques et tests

| Commande | Résultat |
|---|---|
| `manage.py check` | PASS |
| `manage.py makemigrations --check --dry-run` | PASS — aucune migration manquante |
| `ruff check .` | PASS |
| `git diff --check` | PASS |
| Tests ciblés ST/CTC (`test_st_space_isolation`, `test_st_spaces`, `test_st_matrix_v3`, `test_st_backend_operations`, `test_ctc_experts_directory`) | **71 passed** |

Remarque : la suite complète lancée en local (`--reuse-db --no-migrations`) conserve
13 échecs préexistants hors périmètre (routes Phoenix/norms/pilotage/activité), non touchés
par cette passe. Les tests ciblés du périmètre ST passent intégralement.

## Captures à relire en priorité

- `ST-V3-01/home_pc.png`, `home_mobile.png`, `home_pc_dark.png`
- `ST-V3-08/planning_pc.png` (badge « Module à venir »)
- `ST-V3-10/ged_pc.png`, `ptn_pc.png`
- `ST-V3-13/legal_pc.png`
- `ST-V3-17/home_pc.png`
