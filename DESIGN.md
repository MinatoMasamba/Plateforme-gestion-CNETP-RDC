# Design des interfaces CNE-ITP

Le lecteur doit pouvoir identifier son espace, comprendre où en est son dossier et trouver la prochaine action autorisée. Conserver l’en-tête, la navigation, le vocabulaire et les repères du rôle actif, y compris en maquette. Une demande de refonte locale reste limitée à la zone demandée.

## Composer à partir du travail réel

- **Liste de dossiers** — Donner la première place à la recherche, au filtre actif et aux dossiers. Aligner les dates et les actions, laisser respirer les titres longs. Sur mobile, regrouper référence, état et échéance par dossier. Réserver le défilement horizontal local aux comparaisons qui exigent les colonnes.
- **Lecture ou édition** — Donner la largeur utile au document. Grouper les outils au point d’usage et maintenir la sélection, le défilement et le brouillon à la fermeture du panneau. Sur mobile, vérifier le clavier et l’accès à Enregistrer.
- **Décision** — Montrer l’objet, sa version, son état et la conséquence avant l’action. Distinguer l’action principale, l’alternative et l’action destructive. Respecter les droits et transitions du serveur.
- **Message** — Nommer l’objet et proposer une suite possible. Préférer « Aucun dossier pour ces filtres » avec « Effacer les filtres » à « Aucune donnée ». Ne jamais annoncer un enregistrement avant confirmation.

## Utiliser les styles de la surface

| Rôle | Repère clair | Web | Flutter |
|---|---|---|---|
| Identité bleue | `#0095c9` | Charte RDC | `AppColors.rdcBlue` |
| Jaune institutionnel | `#fff24b` | Accent ponctuel avec texte sombre | `AppColors.rdcYellow` |
| Rouge institutionnel | `#db3832` | Identité | `AppColors.rdcRed` |
| Fond | `#f4f8fc` | `--ui-page` | `AppColors.page` |
| Texte | `#0f172a` | `--ui-text` | `AppColors.text` |
| Accent fonctionnel | `#2563eb` | `--ui-accent` | `AppColors.accent` |

Ces valeurs aident à comparer les rendus. Utiliser le thème effectif du composant. Le thème Flutter général emploie le bleu RDC comme primaire. Vérifier le contraste réel de chaque couple texte/fond, notamment sur le bleu RDC. Employer les couleurs de statut avec un libellé. Tester les variantes sombres déjà offertes.

- Web — Inspecter [institutional-ui.css](templates/static/css/institutional-ui.css), les feuilles chargées et les styles calculés. Réutiliser selon le contexte `.institutional-primary`, `.institutional-empty`, `.institutional-table` et `.institutional-drawer`. Vérifier les interactions et le focus séparément du style.
- Flutter — Partir de [AppTheme](flutter_app/lib/theme/app_theme.dart), [AppColors](flutter_app/lib/theme/app_colors.dart) et des widgets de la fonctionnalité. Examiner aussi les thèmes Expert et Copil. Utiliser les contraintes locales et le facteur de texte. Vérifier les débordements avec les libellés réels.
- Conserver la typographie en place, Inter sur les surfaces partagées. Hiérarchiser titre, section et corps par taille et graisse. Reprendre les espacements voisins ou, pour un nouveau groupe, essayer 8, 16 et 24 px logiques. Aligner les bords du titre, des contrôles et des résultats.
- Une séparation doit aider à lire un groupe. Supprimer cartes imbriquées, ombres, dégradés, pictogrammes et compteurs qui ne transmettent rien. Préserver les motifs existants utiles. Respecter la réduction des animations.
- Viser un contraste de 4,5:1 pour le texte courant et 3:1 pour le grand texte et les repères interactifs. Prévoir des cibles tactiles de 44 px logiques si possible. Vérifier l’ordre de tabulation, le nom accessible, le focus visible, la fermeture et le retour du focus, le zoom à 200 % et les erreurs proches du champ.

## Actualiser les références

Avant chaque mission de design, consulter le web pour vérifier les pratiques récentes qui répondent au parcours à traiter. Privilégier les systèmes de design documentés, les notes de version datées et les résultats de recherche utilisateur. Pour une cible 2027, vérifier si la pratique est déjà publiée ou annoncée dans une feuille de route. Reporter dans la revue la source, la date de consultation et le choix d’interface qu’elle a éclairé.

- **Écrans de suivi** — Mettre l’information qui appelle une action en tête, accompagner l’état d’un libellé et placer le lien vers la suite du travail près de l’information. Références consultées en décembre 2026. [DWP · Designing data interfaces](https://design-system.dwp.gov.uk/get-started/data-interfaces) · [GOV.UK · Task list](https://design-system.service.gov.uk/components/task-list/)
- **Graphiques** — Choisir la forme selon la comparaison attendue et rendre les valeurs lisibles sans dépendre de la couleur. Référence vérifiée en décembre 2026. [IBM Carbon · Fondations et visualisation](https://www.carbondesignsystem.com/getting-started/designing/overview)

[Choisir un prompt et préparer la recette](docs/design/prompts.md)
