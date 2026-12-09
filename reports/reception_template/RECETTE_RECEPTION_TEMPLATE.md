# Recette — registre de réception ST et menu du poste 6

Date : 1er novembre 2026. Environnement : copie SQLite isolée (`/tmp/reception_template.sqlite3`), e-mails et services externes désactivés, Chrome headless.

## Objectif

Appliquer au seul écran de réception le template « Registre & circuit des normes (7 Tomes) », sans modifier les autres étapes, et aligner le menu ST-V3-06 sur le fichier `prompt` :

- Réception norme
- Mes travaux
- Demande et traitement
- Circuit des normes
- Rapport

Les entrées existantes « Réunions » et « Organisation du ST » sont conservées.

## Modifications

- `web/ctc_views.py` : la file de réception est annotée avec le tome réel (`SC` de la réception), le groupe, la version, le statut de réception, le nombre de pièces et le nombre de fichiers GED. Les relations sont préchargées (`select_related` / `prefetch_related`) pour éviter les requêtes par ligne.
- `templates/ctc/app/components/reception_workspace.html` : en-tête « Registre & circuit des normes (7 Tomes) », barre des 7 étapes avec « Réception ST » seule active, filtres recherche / tome / statut, tableau Code & Tome / Intitulé / Groupe / Version / Étape / Documents & avis / Actions, états vides et note de périmètre.
- `templates/static/css/reception-workspace.css` : styles du registre, tableau desktop, cartes tablette/mobile, états de statut et variantes sombres.
- `apps/governance/st_spaces.py` : menu ST-V3-06 aligné sur le prompt et ajout de `rapports` aux vues autorisées du poste 6.
- Les hooks existants sont conservés : `data-reception-workspace`, `data-reception-id`, `data-start-process`, `data-rx-registry`, ainsi que `post6_admin.html` et `post6-admin.js`.

## Comportement vérifié

- La réception reste une réception contrôlée : « Préparer la réception » ouvre le formulaire du poste 6 avec le dossier préselectionné. Aucun bouton ne contourne le vote, les pièces et la validation administrative ; « Voir » ouvre le dossier en lecture.
- Les filtres recherche, tome et statut ainsi que la réinitialisation fonctionnent.
- Les compteurs « à réceptionner », « brouillons », « anomalies » et « enregistrées » sont calculés depuis les données réelles de la file.

## Résultat navigateur

`scripts/check_reception_template.py` sur 1440 × 1000, 1024 × 1100 et 390 × 844 :

| Contrôle | Desktop | Tablette | Mobile |
|---|---|---|---|
| 7 étapes, « Réception ST » active | PASS | PASS | PASS |
| Tableau / cartes de réception | PASS | PASS | PASS |
| Recherche + filtres tome/statut + reset | PASS | PASS | PASS |
| « Préparer la réception » préselectionne le dossier | PASS | PASS | PASS |
| Entrées de menu demandées présentes | PASS | PASS | PASS |
| Navigation menu (Mes travaux, Demandes, Circuit, Rapport) | PASS | — | — |
| Débordement horizontal de page | non | non | non |
| Erreurs JavaScript | 0 | 0 | 0 |

Preuves : `recette.json`, captures `registre_{desktop,tablet,mobile}_top.png`, `registre_{desktop,tablet,mobile}_table.png`, `preparation_{desktop,tablet,mobile}.png`.

## Tests automatisés

- `pytest tests/test_st_spaces.py tests/test_st_space_isolation.py` → 22 réussis.
- `pytest tests/test_post6_administration.py` → 10 réussis.
- `pytest tests/test_st_matrix_v3.py tests/test_ctc_settings.py tests/test_ctc_supervision.py` → 40 réussis.
- `python manage.py check` → aucun problème.
- `python manage.py makemigrations --check --dry-run` → aucune modification détectée.
- `ruff check .` → aucun problème.
- `node --check` sur le script inline de la vue → OK.

## Limites

- Les données du tableau sont des dossiers synthétiques de recette dans une copie isolée ; elles ne constituent pas une réception officielle.
- Un dossier sans réception administrative affiche « Tome à confirmer » : le tome ne peut pas être déduit d'un champ `Norme` inexistant.
- Le prompt parle d'un simple clic « reçu » ; le backend interdit ce raccourci pour le poste 6. L'action contrôlée avec vote et justificatifs est conservée et reste la seule voie d'enregistrement.
