# AUDIT TRANSVERSAL C — INTERFACE ET EXPÉRIENCE UTILISATEUR

Audit en lecture seule. Niveaux CODE / VISIBLE / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Inventaire des écrans
### 1.1 Montés et alimentés
dashboard (legacy), coordination/espaces P1-P4, dossiers, assignations, ctc_requests, assistant_executif→reception_workspace→post6_admin, financial (statique), statistiques, experts, tracabilite, reunions (implémenté), drive (legacy), archives, parametres, matrice_st, rapports (post 6), indexation/ged/codification/versions/consolidation/delays/ptn/legal/travaux, ged_versions/anomalies/activity, aide, notifications, annuaire, modale permission, widget IA.
Preuves : `app.html:138-300` ; `space_home.html:2,54,159`.

### 1.2 « Module à venir » (12 placeholders, `space_module_placeholder.html`)
planning, deliverables, alerts, exams (ST-P1 3/5) ; contributions, expenses, statements (ST-P3) ; accounts, backups, training, communication, usagers (**ST-P4 5/5**). `app.html:177-215` ; `st_spaces.py:88-186`. CODE.

### 1.3 Orphelins / morts
- **15/16 fichiers `templates/ctc/composants/` non inclus** (seul `ctc_permission_modal.html` monté, `app.html:299`) : `console_arbitrage_retards`, `hub_routage_documentaire`, `serveur_sig`, `methodologie_chronogramme`, `matrice_impacts_eco_env`, `console_legistique_ctc`, `console_enquete_publique`, `grand_livre_comptable`, `hero_header` (CTC), `console_admin_systeme`, `ctc_pending_requests_panel`, `interface_saisie_massive`, `livre_cadrage_industriel`, `locked_ctc_module`, `widget_traduction_iso`. CODE.
- `templates/ctc/app/components/` : `access_lock.html`, `ctm_detail_modal.html`, `placeholder_view.html` (0 référence). `ctm_working_groups_modal.html` inclus mais fonction JS sans appelant. `templates/ctc/reports_workspace.html` mort. CODE.

P1.1 — couche de widgets métier privilégiés absente : les analystes legacy n'ont aucun formulaire d'examen ; « Mes Assignations » ouvre la lecture. Confiance élevée.

## 2. Problèmes UI
- **P1.1** Widgets métier privilégiés absents (15 orphelins). `dashboard_module.html` n'inclut aucun widget conditionnel (`dashboard_module.html:268`).
- **P1.2** Budget & Comptabilité : montants `USD 47,200/12,850/3,400` codés en dur sans mention démo (`financial_module.html:22-32,57-72`), boutons `Nouvelle ligne`/`Actions rapides` sans handler (`:40-43,114-122`).
- **P1.3** Menus d'espace à 100 % placeholders (ST-P4, formation/communication).
- **P2.1** Raccourci topbar « Espace Drive » mort pour ST v3 (`topbar_module.html:75-82` ; `drive` absent de `st_allowed_views`, `st_spaces.py:200-216`).
- **P2.2** « Arbitrage des retards » sans arbitrage (`delays_view.html:23`).
- **P2.3** Transitions d'étape sans confirmation (`dossiers_view.html:249-273`).
- **P2.4** Doc de navigation décalée (réunions, drive).
- **P2.5** Accès legacy par hash à des écrans hors périmètre (`app.html:401-405`).
- **P2.6** Champ « Échéance » factice + filtres `disabled` (`ctc_requests_module.html:4-5`).
- **P3.1** Typographie mobile forcée `0.82rem` (`app.html:79-100`).
- **P3.2** Tableaux sans `overflow-x` (`drive_view.html:68`, ged, reception).
- **P3.3** Menu profil sans `aria-expanded` (`topbar_module.html:99`).
- **P3.4** `alert()` au lieu de toasts (`reports_module.html:194,203`).
- **P3.5** Modale « groupes CTM » inaccessible.

## 3. Design system / responsive
- Palette officielle `#0095c9/#fff24b/#db3832` bien utilisée pour header/CTA/accents (44 occurrences `#0095c9`).
- **Divergences P2/P3** : `institutional-ui.css` définit `--ui-accent:#2563eb` (`:8,34`), `--ui-lime:#d9ff25`/`#c5e736` (`:15,88`), dégradés violets `#6c63ff/#4f8cff` (`:224-228`) ; `parametres_module.html:6-7` violet `#5b00e6` ; `financial_module.html` et `livre_cadrage_industriel.html` violets ; `matrice_impacts_eco_env` émeraude. Hors palette.
- **Responsive** : shell correct (`100dvh`, scroll, safe-area, sidebar mobile <768 px avec Échap), grilles adaptatives ; faiblesses typographie et tableaux `nowrap`.
- `institutional-secondary` défini seulement sous `.cnetp-premium` (`ctc-supervision.css:79-83`) → templates détachés non stylés. À ARBITRER.

## 4. Cinq cas d'usage
1. Coordonnateur ST v3, « Cotisations et jetons » → placeholder.
2. Analyste legacy `veille_acgt` → aucun formulaire ISO (widget orphelin), lecture seule.
3. GAF « Budget & Comptabilité » → montants fictifs, boutons inertes.
4. Utilisateur ST v3 « Espace Drive » topbar → toast + retour accueil.
5. Assistant exécutif réception (poste 6) → parcours fonctionnel (sauf absence de confirmation depuis `dossiers_view`).

## 5. Verdict
Architecture du shell **solide et cohérente** (routage par visibilité serveur, sidebar mobile, garde-fous, toasts, design system partagé), mais **surface fonctionnelle très inférieure aux menus/docs** : 15 composants orphelins, 12 placeholders (dont tout le Pôle 4), financier fictif non signalé, incohérences menu↔vue, dérive de palette, finition mobile/a11y à reprendre. Aucun P0 (risque fonctionnel/confiance, pas de sécurité des données). Limite : 100 % statique, aucun test navigateur.
