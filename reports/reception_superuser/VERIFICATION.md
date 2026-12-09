# Réception et enregistrement — compte superuser

Compte ciblé par nom ET adresse : `superuser`, `sourceacademique@gmail.com`, utilisateur 162 / expert 156. L’autre compte partageant cette adresse n’a pas reçu cette attribution.

Poste attribué dans la base locale : `ST-V3-06`, assistant de direction et secrétaire de séance, sous-rôle `assistant_executif`, Coordination. Mandat 17, référence explicite de la demande utilisateur du 31 octobre 2026. L’identité du titulaire publiée dans le référentiel n’a pas été réécrite. Aucun mot de passe ni drapeau administrateur n’a été modifié ; aucun courriel réel envoyé pendant l’attribution.

## Interface de travail

Chemin : `/ctc/#assistant_executif`.

L’écran présente la file de réception, les compteurs calculés depuis les dossiers autorisés, l’ouverture du dossier et le bouton «Enregistrer la réception». Après enregistrement : auteur et date visibles, bouton retiré, attente du rapport de SC. Ce reçu est une confirmation affichée dans l’interface ; aucun accusé PDF n’est annoncé.

La feuille `templates/static/css/reception-workspace.css` fournit la mise en page complète : en-tête bleu institutionnel, indicateurs, cartes, états, boutons, responsive et mode sombre. Animations d’ouverture et de survol ; réduction des animations respectée. Les filtres Tous / À réceptionner / Enregistrés, la recherche et le bouton de défilement fonctionnent sur les données affichées.

## Résultats contrôlés

- Visualisation du compte sur la base réelle en PC et mobile, sans action sur ses dossiers métier.
- Sur une copie isolée : deux dossiers synthétiques, clic réel de réception PC/mobile, HTTP 200, auteur 156 et date enregistrés, état RECEPTION conservé, événement d’audit présent.
- Deuxième réception refusée HTTP 400.
- Indexation et validation d’entrée refusées HTTP 403 pour ce poste, y compris avec `is_superuser=True` dans ces actions ST. Les droits globaux d’administration restent présents.
- Aucun débordement horizontal ni erreur JavaScript relevés ; recherche, filtres et défilement testés ; préférence de réduction des animations vérifiée.
- 19 tests ciblés réussis ; Ruff et contrôle des espaces réussis.

## Publication du CSS

Le nouveau CSS renvoyait initialement HTTP 404 sur le serveur 8001. `collectstatic --noinput` a été exécuté, puis le serveur de développement a rechargé sa carte des fichiers statiques. Le fichier répond désormais HTTP 200. Aucun fichier de `staticfiles` n’a été édité à la main.

## Preuves

- `attribution.json` : affectation persistante.
- `verification_reception.json` et `style_verification_reception.json` : clics, données, audit et refus sur copie isolée.
- `style_visualisation_live.json` : visualisation, filtres, CSS et défilement.
- `serveur_8001.log` et captures `serveur_8001_*` : contrôle du serveur habituel.
- `style_live_*`, `style_recette_*` : captures avant/après et file de travail.
- `tests.log`, `collectstatic.log` : vérifications techniques.
- Script reproductible : `scripts/check_reception_superuser.py`. `--live` ne réalise aucune réception ; sans cette option, les opérations métier portent sur une copie isolée.
