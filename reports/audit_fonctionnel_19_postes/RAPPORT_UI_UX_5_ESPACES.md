# Rapport UI/UX des cinq espaces

Date : 31 octobre 2026. Preuves sur copie isolée ; aucune nomination réelle ni diffusion extérieure.

La séparation chef/membre est visible : accueil de supervision des chefs et ateliers par fonction. Cela ne rend pas opérationnels les modules d’attente.

| Problème | Conséquence utilisateur | Source / preuve | Décision |
|---|---|---|---|
| Planification, livrables, examens, formation et usagers : écrans d’attente | Utilisateur incapable de finir sa mission | `templates/ctc/app/app.html`, attribut `data-st-incomplete` | NON IMPLÉMENTÉ |
| Avis juridiques auparavant en écran d’attente | Le pôle 3 ne pouvait ni instruire ni verser un avis | `legal_view.html`, `legal-workspace.js` | Corrigé : module v3 testé desktop/tablette/mobile (`reports/poste13_legal/`) |
| GED en lecture, absence du dépôt contrôlé | Impossible de saisir fichier et métadonnées requis | `ged_view.html`, `indexation_view.html` | NON IMPLÉMENTÉ pour le dépôt |
| PTN avec valeur/unité/tome dans un texte libre | Impossible de filtrer/valider précisément chaque dimension | `ptn-create-form` | PARTIEL |
| Réunion intitulée «Envoyer la convocation» sans sélection des invités | Confusion entre créer une réunion et convoquer effectivement | `reunions_view.html` | PARTIEL |
| Bouton Valider proposé pendant examens non achevés | Promesse d’action contraire aux préconditions | `space_home.html` | Corrigé : entrée distincte, décision finale signalée en attente du circuit P1 |
| Formulaires, dossier, résultat ou statistiques absents selon le poste | Capture demandée impossible sans inventer une fonction | Matrice besoins | Absence à traiter comme anomalie fonctionnelle |

Le navigateur utilise les ressources locales ; CDN externes neutralisés dans la recette. Les erreurs JavaScript et débordements mesurés ne certifient ni tous les contrastes ni une conformité WCAG complète. Le contact flottant peut recouvrir du contenu sur téléphone : point de vigilance.

## Couverture constatée lors de la génération

38 parcours navigateur enregistrés sur 38 attendus.

Recette complémentaire du 1er novembre 2026 : avis juridiques (postes 13/14) — 4 captures desktop, 2 tablette, 2 mobile, aucun débordement ni erreur JavaScript ; `reports/poste13_legal/recette.json`.

| Poste | Format | Chargement/parcours | Modules absents constatés |
|---|---|---|---|
| 1 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 1 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 2 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 2 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 3 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 3 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 4 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 4 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 5 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 5 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 6 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 6 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 7 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 7 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 8 | desktop | Capturé ; ne vaut pas PASS métier | planning, deliverables, exams |
| 8 | mobile | Capturé ; ne vaut pas PASS métier | planning, deliverables, exams |
| 9 | desktop | Capturé ; ne vaut pas PASS métier | deliverables, alerts |
| 9 | mobile | Capturé ; ne vaut pas PASS métier | deliverables, alerts |
| 10 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 10 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 11 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 11 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 12 | desktop | Capturé ; ne vaut pas PASS métier | — |
| 12 | mobile | Capturé ; ne vaut pas PASS métier | — |
| 13 | desktop | Capturé ; ne vaut pas PASS métier | legal, contributions, statements |
| 13 | mobile | Capturé ; ne vaut pas PASS métier | legal, contributions, statements |
| 14 | desktop | Capturé ; ne vaut pas PASS métier | legal, contributions, statements |
| 14 | mobile | Capturé ; ne vaut pas PASS métier | legal, contributions, statements |
| 15 | desktop | Capturé ; ne vaut pas PASS métier | contributions, expenses |
| 15 | mobile | Capturé ; ne vaut pas PASS métier | contributions, expenses |
| 16 | desktop | Capturé ; ne vaut pas PASS métier | contributions, expenses |
| 16 | mobile | Capturé ; ne vaut pas PASS métier | contributions, expenses |
| 17 | desktop | Capturé ; ne vaut pas PASS métier | accounts, backups, training, communication, usagers |
| 17 | mobile | Capturé ; ne vaut pas PASS métier | accounts, backups, training, communication, usagers |
| 18 | desktop | Capturé ; ne vaut pas PASS métier | accounts, backups |
| 18 | mobile | Capturé ; ne vaut pas PASS métier | accounts, backups |
| 19 | desktop | Capturé ; ne vaut pas PASS métier | communication, usagers |
| 19 | mobile | Capturé ; ne vaut pas PASS métier | communication, usagers |

Captures : `captures/01` à `captures/19`. Certaines vues sont des listes vides ou écrans d’attente : elles restent des preuves d’absence, pas des résultats réussis. Le manifeste exact est `preuves/resultats.json`.

## Anomalies révélées par la saisie réelle

La capture initiale `captures/12/ptn_resultat_desktop.png` montre une erreur JSON après enregistrement. La réponse réseau était 201 : ce cas démontre la nécessité de vérifier aussi le résultat visible. Le contrat de réponse a été corrigé dans les quatre composants concernés. Revisualisation : `captures/12/operation_corrigee_desktop.png` et `operation_corrigee_mobile.png`.

Les captures `captures/06/reception_corrigee_*` et `acces_dossiers_corrige_*` montrent le nouveau chemin cliquable vers les dossiers. Les écrans `captures/08/planning_mobile.png`, `captures/18/accounts_mobile.png` et `captures/19/communication_desktop.png` confirment les fonctions encore absentes.

Vue d’ensemble des accueils examinée ; vues GED, assistant, PTN, planification, comptes et communication examinées en détail. Les captures restantes constituent une couverture documentaire, sans certification exhaustive de contraste ni de chaque mise en page.

### Revisualisation finale des corrections

`preuves/operations_recapture_finale.log` confirme les quatre saisies depuis les formulaires : réunion poste 7 et PTN poste 12, en PC et mobile, HTTP 201 puis ligne créée retrouvée dans la vue après rechargement, sans erreur JSON. `preuves/ptn_correction_db.json` confirme les révisions PTN persistées. La capture mobile montre le formulaire remis à zéro et les champs agrandis ; la liste est plus bas dans la page. Cela valide ces sous-opérations, pas les convocations reçues ni le cycle complet d’un PTN.

Les champs de saisie et boutons des formulaires ont reçu une hauteur minimale de 42 px ; les zones de texte restent extensibles. La couverture initiale compte 38 parcours et 19 postes, sans erreur JavaScript enregistrée ; l’erreur PTN initiale était capturée par le formulaire, donc absente du journal pageerror.

## Mise à jour du 1er novembre 2026 — GED du poste 11

Le diagnostic ci-dessus correspond à l’audit initial et n’est pas une photographie automatiquement actualisée de tous les modules. Le lot GED a depuis ajouté le dépôt privé contrôlé, l’indexation sur rapport réel, les codes autorisés par le chef, les versions, la comparaison, la restauration, les anomalies et leur résolution. Les anciens constats d’absence de ces fonctions pour le poste 11 sont remplacés par cette nouvelle recette ciblée.

Le parcours réception → rapport réel → autorisation du code → indexation du poste 11 → confirmation documentaire du poste 10 → validation d’entrée par la coordination a été exécuté sur copie isolée. La norme reste à RECEPTION après l’indexation ; seule la coordination la fait passer à l’étape suivante. Aucun PASS global des 19 missions n’est déduit de ce résultat.

Références actuelles : [recette du poste 11](../poste11_ged/RECETTE_POSTE11.md), [design system](../poste11_ged/DESIGN_SYSTEM.md), [contrôle visuel des 19 postes](../poste11_ged/RAPPORT_UI_19_POSTES.md), [limites et fonctions non opérationnelles](../poste11_ged/FONCTIONNALITES_NON_OPERATIONNELLES.md).
