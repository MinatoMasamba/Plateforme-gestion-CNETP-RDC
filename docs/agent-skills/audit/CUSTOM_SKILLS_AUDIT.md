# CUSTOM_SKILLS_AUDIT.md — Audit des 54 compétences CNE-ITP

Périmètre : 53 compétences créées le 2026-12-16 + `cnetp-design` (préexistante). Aucune n'a été modifiée pendant cet audit (directive de préservation).

## Constat général

Les 53 compétences créées sont des **guides de méthode concis** (150–215 mots, 6 sections, aucune référence ni exemple de code). Elles sont **correctement formées** (frontmatter, métadonnées, structure valides) mais **superficielles sur le plan technique** : elles énoncent des principes et des listes de vérification, sans modèle réutilisable, sans extrait de code, sans exemple bon/mauvais, sans critère chiffré.

Cela correspond au point de vigilance de la revue : un agent ne devient pas designer ou testeur professionnel avec 40 lignes de recommandations génériques.

## Verdict par compétence

Barème identique à `SKILLS_SCORECARD.md`. Toutes les compétences CNE-ITP sont sous 70/100, donc **« insuffisante » en profondeur mesurable**, sauf mention contraire.

| Skill | Famille | Note | Mots | Code | Ressources |
|---|---|---|---|---|---|
| `data-visualization` | Visualisation (13) | 54 | 213 | 0 | non |
| `interactive-charts` | Visualisation (13) | 54 | 201 | 0 | non |
| `advanced-visualization` | Visualisation (13) | 54 | 195 | 0 | non |
| `flutter-charts` | Visualisation (13) | 54 | 169 | 0 | non |
| `dashboard-design` | Visualisation (13) | 54 | 201 | 0 | non |
| `data-table-design` | Visualisation (13) | 54 | 197 | 0 | non |
| `iconography` | Visualisation (13) | 54 | 179 | 0 | non |
| `material-icons` | Visualisation (13) | 54 | 158 | 0 | non |
| `navigation-design` | Visualisation (13) | 54 | 187 | 0 | non |
| `code-display` | Visualisation (13) | 54 | 180 | 0 | non |
| `code-editor` | Visualisation (13) | 54 | 187 | 0 | non |
| `diagram-design` | Visualisation (13) | 54 | 173 | 0 | non |
| `motion-design` | Visualisation (13) | 54 | 181 | 0 | non |
| `humanizer-french` | Rédaction (4) | 54 | 177 | 0 | non |
| `ux-writing` | Rédaction (4) | 54 | 169 | 0 | non |
| `technical-writing` | Rédaction (4) | 54 | 160 | 0 | non |
| `institutional-writing` | Rédaction (4) | 54 | 156 | 0 | non |
| `long-document-processing` | Documents (5) | 54 | 180 | 0 | non |
| `document-indexing` | Documents (5) | 54 | 175 | 0 | non |
| `context-management` | Documents (5) | 54 | 173 | 0 | non |
| `document-verification` | Documents (5) | 54 | 159 | 0 | non |
| `document-versioning` | Documents (5) | 54 | 156 | 0 | non |
| `flutter-ui-design` | Flutter & Dart (9) | 54 | 182 | 0 | non |
| `flutter-widgets` | Flutter & Dart (9) | 54 | 159 | 0 | non |
| `flutter-state-management` | Flutter & Dart (9) | 54 | 163 | 0 | non |
| `flutter-animation` | Flutter & Dart (9) | 54 | 154 | 0 | non |
| `flutter-performance` | Flutter & Dart (9) | 54 | 167 | 0 | non |
| `flutter-accessibility` | Flutter & Dart (9) | 54 | 165 | 0 | non |
| `flutter-security` | Flutter & Dart (9) | 54 | 163 | 0 | non |
| `dart-concurrency` | Flutter & Dart (9) | 54 | 156 | 0 | non |
| `flutter-figma-workflow` | Flutter & Dart (9) | 54 | 170 | 0 | non |
| `html-semantic` | Web & CSS (7) | 54 | 163 | 0 | non |
| `css-modern` | Web & CSS (7) | 54 | 171 | 0 | non |
| `tailwind-css` | Web & CSS (7) | 54 | 177 | 0 | non |
| `javascript-modern` | Web & CSS (7) | 54 | 176 | 0 | non |
| `responsive-web-design` | Web & CSS (7) | 54 | 160 | 0 | non |
| `design-tokens` | Web & CSS (7) | 54 | 165 | 0 | non |
| `component-architecture` | Web & CSS (7) | 54 | 152 | 0 | non |
| `django-architecture` | Django & API (6) | 54 | 168 | 0 | non |
| `django-rest-framework` | Django & API (6) | 54 | 166 | 0 | non |
| `django-templates` | Django & API (6) | 54 | 155 | 0 | non |
| `django-security` | Django & API (6) | 54 | 172 | 0 | non |
| `database-optimization` | Django & API (6) | 54 | 162 | 0 | non |
| `api-design` | Django & API (6) | 54 | 167 | 0 | non |
| `natural-language-testing` | Tests (9) | 48 | 146 | 0 | non |
| `end-to-end-testing` | Tests (9) | 48 | 148 | 0 | non |
| `visual-regression-testing` | Tests (9) | 48 | 147 | 0 | non |
| `accessibility-testing` | Tests (9) | 48 | 145 | 0 | non |
| `security-testing` | Tests (9) | 54 | 150 | 0 | non |
| `api-testing` | Tests (9) | 48 | 139 | 0 | non |
| `role-permission-testing` | Tests (9) | 54 | 152 | 0 | non |
| `performance-testing` | Tests (9) | 48 | 140 | 0 | non |
| `user-acceptance-testing` | Tests (9) | 48 | 141 | 0 | non |
| `cnetp-design` | Projet (1) | 66 | 430 | 0 | non |

## Analyse par famille et besoins d'enrichissement

### Visualisation (13)

Couverture correcte des sujets mais **aucun exemple de code** (aucun snippet Chart.js/ECharts/D3/FL Chart), **aucun modèle de tableau de bord**, **aucune règle chiffrée de sélection de graphique**.
Enrichissement additif : `references/chart-picker.md` (table décisionnelle par type de donnée), `references/dashboard-layouts.md` (modèles), `references/dashboard-examples.md` (bon/mauvais), extraits de code pour Chart.js et FL Chart, critères mesurables (nb de séries, accessibilité, temps de rendu).

### Rédaction (4)

Concepts pertinents mais **génériques** : pas de modèle de note administrative, pas de glossaire CNE-ITP, pas de registre de formulation métier.
Enrichissement : `references/glossaire-cnetp.md` (termes CTM/WG/GT/SC/CTC/Copil/Phoenix/NCD/JO), modèles de courrier/compte rendu, exemples de formulations institutionnelles, lien vers `humanizer` externe pour la relecture.

### Documents (5)

Les tâches décrites (documents longs, indexation, contexte, vérification, versionnage) sont **réelles mais sans procédure opérationnelle** (pas de commandes, pas de pipeline, pas de format de sortie).
Enrichissement : chaînage explicite vers `docx`/`pdf`/`xlsx`/`pptx` externes, scripts d'extraction d'index, gabarit de rapport de vérification, seuils de longueur pour le découpage.

### Flutter & Dart (9)

Reprend les bonnes pratiques mais **sans extrait Dart** et **sans lien vers les skills Flutter/Dart officiels installés** (25 + 15). Risque de redondance avec `flutter-*`/`dart-*` officiels.
Enrichissement : pointer vers les skills officiels (`flutter-apply-architecture-best-practices`, `flutter-use-http-package`, etc.), ajouter des snippets Dart concrets pour l'état, l'animation, la sécurité ; documenter la parité web/Flutter réelle (`AUDIT_PARITE_UI_UX.md`).

### Web & CSS (7)

Bonnes intentions mais **pas d'exemples HTML/CSS/Tailwind**, pas de mapping des tokens réels (`institutional-ui.css`), pas de snippet de grille responsive.
Enrichissement : extraits des tokens (`#0095c9`, `#fff24b`, `#db3832`), composants d'exemple (bouton, tableau, formulaire), grilles Grid/Flexbox commentées, lien `web-design-guidelines`.

### Django & API (6)

Sujets justes mais **aucun exemple de modèle/sérialiseur/vue/permission**, pas de référence aux routeurs `api/v1/urls.py`, pas de schéma de migration.
Enrichissement : snippets DRF (ModelViewSet, permission personnalisée, sérialiseur), exemples de services métier `apps/<domain>/`, checklist de migration, lien `django-security` et `api/v1/`.

### Tests (9)

Listes de contrôle utiles mais **sans scénario exécutable**, sans commande pytest/Playwright concrète, sans gabarit de rapport.
Enrichissement : exemples pytest par rôle (`seed_e2e`, `X-CSRFToken`, `Referer`), snippet Playwright, gabarit de recette métier, critères chiffrés (latence, couverture).

### Projet (1)

`cnetp-design` est **concise mais pertinente** (règles de rendu réel, captures ordinateur/mobile, signaux des états non observés). Sa note faible est due au barème de volume, pas à la qualité. À conserver telle quelle ; éventuellement compléter par `references/` sans toucher au corps.

## Règle appliquée pendant l'audit

- **Aucune compétence n'a été modifiée, supprimée, résumée ni remplacée.**

- L'enrichissement **n'est pas réalisé dans les dossiers de compétences** (directive finale). Les besoins ci-dessus sont couverts par la couche contextuelle `../CONTEXT_CNE_ITP.md` et par le recours aux compétences externes équivalentes, jamais par la réécriture des `SKILL.md`.

- Les compétences externes équivalentes (`frontend-design`, `web-design-guidelines`, `humanizer`, `impeccable`, `ui-ux-pro-max`, `flutter-*`, `dart-*`, `docx`/`pdf`/`xlsx`/`pptx`) restent la source technique de référence ; les compétences CNE-ITP servent d'aiguillage contextuel.
