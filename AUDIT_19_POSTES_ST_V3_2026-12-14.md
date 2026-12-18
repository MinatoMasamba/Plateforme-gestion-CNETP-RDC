# Audit des 19 postes ST v3 — enrichissement des interfaces métier

Date d'audit : 14/12/2026 — base `db.sqlite3` locale (instantané) — code du dépôt courant.
Référence : `prompt` (mission d'enrichissement) + `AGENTS.md`.
Périmètre : **matrice ST v3 du 31/10/2026** (`apps/governance/st_matrix.py`), soit **19 postes / 5 espaces**.
Ce n'est **pas** la matrice Phoenix 24 postes de la seconde partie du prompt : les deux référentiels ne doivent pas être fusionnés. Cet audit suit le référentiel réellement chargé (ST v3).

**Directive en cours :** enrichir les pages de travail. Les observations ci-dessous sur les modules de rapports sont un inventaire de l'existant, pas un chantier à développer dans cette mission. Les intitulés et missions des 19 postes proviennent de la matrice ST v3 ; les responsabilités détaillées qui ne sont pas inscrites dans un mandat restent à confirmer.

---

## 1. Conclusions principales

1. Les interfaces métier existent déjà et sont nombreuses (`templates/ctc/app/`, 57 composants, shell `ctc/app/app.html`). Le travail demandé est un **enrichissement**, pas une reconstruction.
2. L'interface et les données présentent deux écarts distincts : des informations déjà servies par le backend ne sont pas visibles dans certaines pages métier, tandis que plusieurs registres sont réellement vides dans la copie locale (`Tache`, `STRecord`, `STLegalRequest`, `Presence`, `STPVVersion`, `ActivityAggregate`). Il faut traiter les deux cas différemment.
3. Deux circuits de rapports existent dans le dépôt ; ils sont recensés ici uniquement pour éviter de confondre les données métier avec la génération de rapports :
   - `apps/reporting` (institutionnel) : nécessite une `OrganisationVersion` **ACTIVE** + `HabilitationAction` + `ReportTypePermission`. Or aucune version n'est ACTIVE et il y a **0 habilitation** → circuit **inaccessible** en l'état.
   - `governance.st_reports` (rapports de travail ST, `/ctc/rapports/`) : nécessite un mandat ST v3 actif via `STAccessPolicy`. Il y a **68 modèles** `STReportTemplate` mais **0 rapport** enregistré. C'est le circuit vivant à faire évoluer.
4. L'accès « Mes rapports » varie selon le poste. Cette mission porte sur les **données consultables dans les pages métier** ; elle n'ajoute pas cet accès et ne modifie aucun circuit de rapport.
5. Des indicateurs existent dans `st_workday`, `st_permissions` et plusieurs vues spécialisées. Chaque enrichissement doit repartir de leur périmètre serveur plutôt que de reprendre le seul menu comme preuve d'autorisation.
6. Seuls **4 mandats ST v3 actifs** existent (comptes de démonstration : `demo-6`, `demo-10`, `ctc1@cnetp.cd`, `minato1`). La majorité des 19 postes n'est pas incarnée par un compte réel. Aucun mandat ne doit être inventé dans la base institutionnelle.
7. Les vues de supervision (coordination, statistiques, dossiers, traçabilité) sont les plus riches ; les vues spécialisées (formation, relations usagers, logistique, indicateurs) sont **partielles ou des placeholders explicites**.

---

## 2. État réel de la base (instantané 14/12/2026)

### 2.1 Référentiel et mandats

| Élément | Valeur |
|---|---|
| `OrganisationVersion` | 3 (2 `PROPOSED`, 1 `SUSPENDED` = ST v3) |
| `STAccessPolicy` | 1, `enabled=True`, pointe sur ST v3 |
| `Organe` | 33 (dont ST + 4 pôles ST v3 `VALIDATED`) |
| `PosteOrganisation` | 142 (dont 19 postes ST v3) |
| `MandatOrganisation` | 23 — **21 ACTIVE** (17 sur v2 `PROPOSED`, **4 sur ST v3**), 2 `ENDED` |
| `HabilitationAction` | **0** |
| `CTCMembership` | 28 |
| `Demande` / `CopilRapport` | 0 / 0 |
| `NominationCTC` | 23 |
| `PermissionRequest` | 4 |
| `GroupeCible` | 35 |
| `AffectationSousCommission` | 99 |

Conséquence : `actor_mandate` (gardien de tous les services ST) échoue pour tout compte sans mandat ST v3 actif. L'interface redirige vers l'espace générique.

### 2.2 Données métier disponibles vs vides

| Domaine | Modèle | Présent |
|---|---|---|
| Normes | `Norme` / `NormeVersion` / `ChangementVersion` | 36 / 55 / 66 |
| Circuit | `CTCProcessus` | 5 |
| Réception (poste 06) | `STReception` / `STReceptionPiece` | 4 / 11 |
| PV | `STPVVersion` | **0** |
| GED | `STGEDCode` / `STGEDFile` / `STGEDIndexation` / `STGEDConfirmation` / `STGEDAnomaly` | 3 / 12 / 6 / 5 / **0** |
| Juridique | `STLegalRequest` / `STLegalOpinion` | **0 / 0** |
| Registres ST (PTN / finance / travaux) | `STRecord` / `STRecordRevision` / `STConfirmation` | **0 / 0 / 0** |
| Rapports ST | `STReportTemplate` / `STReport` / `STReportVersion` | **68 / 0 / 0** |
| Rapports institutionnels | `reporting.Report` / `ReportTypePermission` / `FinancialLine` | **0 / 0 / 0** |
| Tâches | `Tache` | **0** |
| Activité | `ActivitySession` / `ActivityPulse` / `ActivityAggregate` | 168 / 4 029 / **0** |
| Attentes / absences / hors-ligne | `WorkExpectation` / `JustifiedAbsence` / `OffPlatformWork` | **0 / 0 / 0** |
| Alertes activité | `ActivityAlert` | **0** |
| Réunions | `Reunion` / `Presence` / `ProcessusVerbaux` | 2 / **0 / 0** |
| Revues spécialisées | `ISOReview` / `LegisticReview` / `ScheduleReview` | **0 / 1 / 0** |
| Messagerie | `Message` / `InstitutionalDispatch` | 44 / 1 |
| Notifications | `Notification` | 313 |
| Paiements | `Paiement` / `JetonPresence` | **0 / 1** |

Lecture : sans `Tache`, sans registres ST, sans demandes juridiques, sans présences et sans PV, les écrans « Plan de travail », « Livrables », « Alertes », « PTN », « Finance », « Juridique », « Réunions » affichent des états vides légitimes. Ce n'est pas un défaut d'UI mais un défaut d'alimentation.

---

## 3. Architecture actuelle des espaces

- Shell SPA : `templates/ctc/app/app.html`, routage par `view-*`. Les vues autorisées sont filtrées par `CTCDashboardView` (`st_allowed_views` → 403 sinon).
- Contexte et périmètre : `apps/governance/st_spaces.py` (`MENUS`, `menu_for_post`, `space_context`, `audit_scope_for`), `st_permissions.py` (`visible_tasks`, `visible_processus`, `visible_meetings`, `visible_st_journal`), `st_matrix.py` (`mandate_capabilities`).
- Agrégateurs : `st_workday.py` (`build_workday`, `build_space_dashboard`), `web/ctc_statistics.py`, `web/ctc_experts.py`, `activity_supervision.py`.
- Services métier : `st_ged.py`, `st_legal.py`, `st_operations.py`, `st_admin_dashboard.py`, `st_reports.py`.
- API : `api/v1/st_ged_views.py`, `st_legal_views.py`, `st_views.py` (records), `st_report_views.py`, `st_admin_views.py`, `st_notification_views.py` ; endpoints transverses `norms`, `norm-versions`, `norm-changes`, `reunions`, `presences`, `pv`, `cotisations`, `paiements`, `jetons`, `activity`, `tasks`, `dashboard/kpis`, `document-history`.
- Rapports : `templates/ctc/app/components/reports_module.html` (front ST) + `api/v1/st_report_views.py` + `governance/st_reports.py` + `st_report_models.py` (+ exports PDF/Word `st_report_exports.py`).
- Rapports institutionnels : `apps/reporting` (`catalog.py` N1–N4, M1–M3, F1–F4, C1–C3, ITP, P1–P9, S-*) — inactif (voir §1.3).

---

## 4. Matrice des 19 postes

Légende : **Interface** = menu réel (`st_spaces.menu_for_post`). **Actuel** = données déjà affichées. **Manquant** = nécessaire au rapport détaillé. **Source** = modèle/service existant. **Permission** = porte d'accès. **Amélioration** = livrable proposé.

### 4.1 Coordination — espace `ST`

| # | Poste | Mission | Interface | Actuel | Manquant | Source | Permission | Amélioration |
|---|---|---|---|---|---|---|---|---|
| 01 | Coordonnateur principal (`coordonnateur_principal`) | Piloter le ST, arbitrer, transmettre au COPIL | coordination, statistiques, dossiers, ctc_requests, delays, reunions + experts/traçabilité/homologations | KPI dossiers/tâches/registres/réunions/membres ; file de validation ; retards ≥14 j ; demandes en attente ; stats SC/GT/CTM ; pipeline CTC ; réunions | Bilan consolidé par pôle ; décisions en attente d'exécution ; conflits de compétence ; comparaison de périodes ; export/impression ; rapport général de coordination | `space_home`, `statistiques_view`, `dossiers_view`, `st_workday`, `JournalMigration` | Mandat ST v3 + `st_is_supervisor` | Vue « Bilan des 5 pôles » consolidant les rapports de pôles ; sélecteur de période ; export CSV/PDF ; fiche décision |
| 02 | Coordonnateur adjoint (`coordonnateur_adjoint`) | Suivi opérationnel, retards, arbitrages | idem 01 | idem 01 (même périmètre, non différencié) | Instructions reçues ; tâches non exécutées ; retards par responsable ; dépendances inter-pôles ; réaffectations | `Tache` (0), `JournalMigration`, `MandatOrganisation` | idem 01 | Filtrer par périmètre d'origine (SG/ITP, SG/RECO, Dircab, Financier) ; tableau retards par responsable |
| 03 | Coordonnateur adjoint (`coordonnateur_adjoint`) | idem 02 (SG/RECO) | idem 01 | idem 01 | idem 02 | idem 02 | idem 01 | idem 02 |
| 04 | Coordonnateur adjoint (`coordonnateur_adjoint`) | idem 02 (Dircab) | idem 01 | idem 01 | idem 02 | idem 02 | idem 01 | idem 02 |
| 05 | Coordonnateur adjoint (`coordonnateur_adjoint`) | idem 02 (Financier) | idem 01 | idem 01 | idem 02 + volet financier consolidé | + `STRecord`, `finance-summary` | idem 01 + accès finance | idem 02 + synthèse financière lecture seule |
| 06 | Assistant de direction / secrétaire de séance (`assistant_executif`) | Réception, instruction des demandes, PV | assistant_executif, assignations, ctc_requests, dossiers, rapports, reunions | Dossiers reçus, états de réception, pièces, fichiers GED, rapport SC attendu, opérations de la semaine, demandes à approuver | Historique transmis/destinataires/accusés ; PV à préparer ; délais de traitement ; journaux ; export bordereau | `st_admin_dashboard`, `STReception`, `STPVVersion` (0), `CTCOperationalRequest` | Mandat ST v3 | Compléter le suivi transmission/accusés ; générer le bordereau exportable ; vue PV |
| 07 | Chef de pôle Logistique (`chef_logistique`) | Organisation des réunions, moyens | coordination, reunions, experts, dossiers | Réunions à venir, KPIs ; annuaire | Besoins matériels, équipements disponibles/utilisés, réceptions, prestations, dépenses justifiées, écarts | Aucun modèle logistique dédié (seulement `Reunion`) | Mandat ST v3 | Créer le registre logistique (moyens/équipements/prestations) ou afficher un état « source absente » explicite |
| 08 | Chef de pôle Planification et suivi (`chef_planification`) | Piloter livrables et travail du chargé de suivi | espace_p1, planning, deliverables, statistiques, exams | KPIs pôle, priorités (bloquées/échéances), membres et charge, revues d'examen | Tâches (0) ; avancement pondéré ; taux d'achèvement ; livrables attendus/réalisés ; retards par membre ; causes | `Tache` (0), `visible_tasks`, `build_exceptions`, `activity_supervision` | Mandat ST v3 + `st_is_supervisor` | Alimenter `Tache` ; vue « charge par membre » + export ; indicateurs calculés côté serveur |
| 09 | Chargé du suivi et des indicateurs (`suivi_indicateurs`) | Suivi des échéances et relances | espace_p1, deliverables, alerts, statistiques | KPIs, priorités/alertes, réunions | Mes indicateurs (aucune tâche) ; évolution quotidienne/hebdo/mensuelle ; retards et causes | `Tache` (0), `ActivitySession`/`Pulse` (présents), `ActivityAggregate` (0) | Mandat ST v3 | Tableau d'indicateurs calculés (session mesurée, déclaré, attentes) ; sélecteur de période |

### 4.2 Pôle 2 — Documentation, codification, PTN

| # | Poste | Mission | Interface | Actuel | Manquant | Source | Permission | Amélioration |
|---|---|---|---|---|---|---|---|---|
| 10 | Chef du pôle Documentation/PTN (`chef_documentation`) | Superviser GED, PTN, consolidation | espace_p2, indexation, ged, ptn, consolidation + rapports | KPIs pôle, file d'indexation, GED (documents/versions/anomalies/activité), registre PTN, consolidation, statistiques GED, codification | Anomalies ouvertes/résolues ; corrections ; documents manquants ; diff de versions par section ; délais médians ; export | `st_ged.py` (`statistics`, `codification_analysis`, `pipeline_*`), `STGEDIndexation`, `STGEDCode`, `ChangementVersion` | Mandat ST v3 + `st_is_supervisor` | Vue consolidation pôle (rapports agents 11/12) ; diff `ChangementVersion` ; export CSV |
| 11 | Gestionnaire GED (`operateur_saisie`) | Indexer, coder, gérer versions | espace_p2, indexation, ged, codification, versions, ged_anomalies, ged_activity | Indexations, codes, versions, anomalies, activité, comparaison historique via API `st/ged` | Auteur/date/justification par version ; modifications par section ; versions obsolètes ; corrections réalisées ; export | `STGEDIndexation`, `STGEDCode`, `NormeVersion`, `ChangementVersion`, `version-history/compare` | Mandat ST v3 + `can_fast_entry` | Enrichir `versions_view` (diff, auteur, dates, justification, état de contrôle) ; export activité |
| 12 | Gestionnaire PTN (`gestionnaire_ptn`) | Registre des paramètres techniques nationaux | espace_p2, ptn, ged, reunions | Mes fiches PTN (liste), enregistrements du pôle | Versions confirmées ; révisions en attente ; source/référence ; dates ; historique de confirmation ; export | `STRecord`/`STRecordRevision`/`STConfirmation` (0), `ptn-register` | Mandat ST v3 + `st_can_manage_ptn` | Vue PTN avec historique des révisions et décisions ; formulaire de révision ; export |

### 4.3 Pôle 3 — Juridique, administratif, financier

| # | Poste | Mission | Interface | Actuel | Manquant | Source | Permission | Amélioration |
|---|---|---|---|---|---|---|---|---|
| 13 | Juriste co-chef de pôle (`expert_juridique`) | Avis juridiques, contrôle | espace_p3, legal, financial, contributions, statements + expenses | Demandes, avis, à confirmer, confirmés, retards, statistiques, journal (API `st/legal`) ; registre financier ; cotisations/jetons | Demandes en retard détaillées ; délais de réponse ; avis rendus/non rendus ; liens GED/pièces ; export | `STLegalRequest`/`STLegalOpinion` (0), `st_legal.statistics`, `STRecord`, `finance-summary` | Mandat ST v3 + pôle 3 | Compléter l'historique et l'export des avis ; vue « dossiers sans réponse » |
| 14 | Juriste co-chef de pôle (`expert_juridique`) | idem 13 | idem 13 | idem 13 | idem 13 | idem 13 | idem 13 | idem 13 |
| 15 | Chargé administratif et financier (`gaf`) | Engagements, dépenses, états | espace_p3, financial, contributions, expenses | Écritures, synthèse (engagements/dépenses), legacy cotisations/paiements/jetons | Lignes confirmées vs estimées ; écarts ; pièces ; délais ; export | `STRecord` (0), `STRecordRevision`, `finance-summary`, `Paiement`/`JetonPresence` | Mandat ST v3 + pôle 3 | Tableau des écritures par état/période ; séparation explicite confirmé/estimé ; export CSV |
| 16 | Chargé administratif et financier (`gaf`) | idem 15 | idem 15 | idem 15 | idem 15 | idem 15 | idem 15 | idem 15 |

### 4.4 Pôle 4 — Appui techniques et Formation

| # | Poste | Mission | Interface | Actuel | Manquant | Source | Permission | Amélioration |
|---|---|---|---|---|---|---|---|---|
| 17 | Chef de pôle Appui et Formation (`chef_appui`) | Superviser exploitation, formation, communication | espace_p4, accounts, backups, training, communication, usagers | KPIs pôle ; sauvegardes (SQLite) ; communication (envois, destinataires) ; **formation = placeholder** ; **usagers = placeholder** | Sessions de formation, présences, évaluations, incidents, sauvegardes/tests de restauration, demandes usagers | Aucun modèle formation/usagers ; `backup_workspace`, `InstitutionalDispatch` | Mandat ST v3 + `st_is_supervisor` | Créer le registre formation (sessions/présences/évaluations) et la boîte usagers, ou maintenir un état « source absente » honnête |
| 18 | Chargé appui technique / informatique (`it_sg_itp`) | Comptes, sauvegardes, incidents | espace_p4, accounts, backups, travaux | Comptes (minimal), sauvegardes, enregistrements du pôle | Diagnostic/incidents, tests de restauration, disponibilité, erreurs, historique | `accounts_workspace`, `backup_workspace`, `STRecord` | Mandat ST v3 + `can_admin_system` | Vue incidents + tests de restauration ; journal technique ; export |
| 19 | Chargé de communication et relations usagers (`communicateur`) | Communication institutionnelle, usagers | espace_p4, communication, usagers, reunions | Communications diffusées, destinataires, états e-mail, lectures confirmées, relances (`communication-workspace.js`) ; **usagers = placeholder** | Demandes usagers (boîte, statut, réponse) ; campagnes/relances consolidées ; taux de lecture par canal ; export | `InstitutionalDispatch`, `Message`, `Notification` ; aucun modèle de demande usager | Mandat ST v3 | Créer le registre des demandes usagers ou état « source absente » ; vue campagnes avec lecture réelle (déjà mesurée) |

---

## 5. Données backend disponibles mais non exposées dans les interfaces

| Donnée calculable | Où elle existe | Interface actuelle | Manque |
|---|---|---|---|
| Différences entre versions (section, ancien/nouveau texte, motif) | `ChangementVersion` (66) + `st_ged.version_history/compare` | `versions_view.html` n'affiche que `reference`, `title`, `version_number` | Tableau de diff, auteur, justification, état de contrôle |
| Version auteur + dates | `NormeVersion.version_author`, `created_at` | partiellement dans `source_suggestions` (rapports institutionnels) | Colonnes dans la GED et l'export |
| Temps d'activité mesuré par agent | `ActivitySession` (168), `ActivityPulse` (4 029) | `activity` API, supervision | Indicateur personnel « mesuré vs déclaré vs attendu » (attentes = 0) |
| Codification/anomalies GED | `st_ged.codification_analysis`, `STGEDAnomaly` | `codification_view`, `ged_anomalies` | Résolution, historique, export |
| Statistiques juridiques (délais, recommandations) | `st_legal.statistics` | `legal_view` onglet Statistiques | Vue « dossiers sans réponse », export |
| Synthèse financière + legacy | `st/records/finance-summary` | `financial_module`, `contributions` | Séparation confirmé/estimé, écarts, export |
| Journal d'audit par portée | `JournalMigration` (130), `core.AuditLog` | `tracabilite_view` | Filtres période/portée, export |
| Communications et lectures | `InstitutionalDispatch`, `communication-workspace.js` | `communication_workspace` | Agrégat par campagne et taux de lecture global |
| Réponses usagers | Aucun modèle | placeholder | Modèle + interface |
| Formation (sessions, présences, évaluations) | Aucun modèle | placeholder | Modèle + interface |
| Logistique (équipements, réceptions, prestations) | Aucun modèle | partiel (réunions) | Modèle + interface |

---

## 6. Matrice des permissions vérifiées

| Porte | Règle vérifiée | Effet constaté |
|---|---|---|
| `actor_mandate` | Mandat `ACTIVE` sur `STAccessPolicy.version` (ST v3), `st_sub_role` non vide, poste `VALIDATED/ACTIVE` | 4 comptes seulement ; tous les services ST (records, GED, legal, rapports) en dépendent |
| `visible_tasks` | Superviseur → tâches des mandats du pôle ; sinon tâches assignées/backup | `Tache`=0 → vide partout |
| `visible_processus` | Par code poste (réception, géospatial, multi-review, industriel) et sinon via tâches visibles | 5 dossiers ; cohérent |
| `visible_meetings` | Organisateur/participant ; direction élargie aux réunions CTC ; chef → organisateur des mandats du pôle | 2 réunions |
| `visible_records` (`st_operations`) | Coordination = tout ; chef pôle 3 = tout ; chef de pôle = son pôle ; sinon créateur | `STRecord`=0 |
| `visible_reports` (`st_reports`) | Coordination = tout ; chef de pôle = pôle + soi ; sinon soi | `STReport`=0 |
| `reporting.*` (institutionnel) | `OrganisationVersion` ACTIVE + `HabilitationAction` + `ReportTypePermission` | **Inaccessible** (0 habilitation, aucune version ACTIVE) |
| `mandate_capabilities` | Capacités par sous-rôle (confirmer, PTN, audit ST/SC, fast entry, GEL, légistique, admin, routage, approbation demandes) | 4 comptes |
| `activity_access_for` | Rôles CTC / direction / permissions Django | `ActivityAggregate`=0, attentes=0 |
| Exports | Mêmes contrôles que la vue ; PDF/Word ST réservés aux rapports approuvés (institutionnel) | Rapports ST exportent PDF/Word depuis l'UI |

---

## 7. Écarts de consultation métier

| Besoin | État observé | Suite nécessaire |
|---|---|---|
| Historique des tâches confiées | L'API personnelle fournit des événements de dossier ; la page de planification ne les montrait pas | Historique maintenant ouvert depuis chaque tâche ; un véritable journal des changements de tâche reste sans source dédiée |
| Période et export des tâches | Page sans filtre de date ni CSV | Filtre des échéances et CSV des lignes visibles ajoutés ; vérifier ensuite le poste 09 avec un mandat de recette identifié |
| Données de suivi par fonction | GED et réception sont plus riches ; formation, logistique et finances dépendent de registres peu ou pas alimentés | Enrichir dans la page métier et signaler la source absente lorsqu'elle l'est |
| Indicateurs comparables | Définitions et périodes inégales entre vues | Afficher source, période, instant d'extraction et détail justifiant chaque total |
| Contrôle des accès | Menus limités et services de visibilité distincts | Tester chaque vue et son accès direct, ainsi que les exports, avec les mandats de recette appropriés |

## 8. Travaux effectués et reste à faire

- **Poste 08, page « Plan de travail » :** filtres d'état, de recherche et d'échéance ; totaux visibles cohérents avec les filtres ; états terminés, bloqués et en retard ; événements de dossier consultables et ouverture agrandie ; export CSV des lignes visibles avec source et instant d'extraction. La page affiche aussi la source et l'heure de sa dernière actualisation. La source reste `/api/v1/tasks/workspace/`, limitée côté serveur à `Tache.assigned_to` pour le compte connecté. La même page est réutilisée par le poste 09, sans élargissement de droits.
- **Contrôles effectués :** `node --check`, `manage.py check`, `tests/test_expert_workspace.py` (2 tests réussis avec `--nomigrations` et une base de test isolée), et recette Playwright sur copie isolée de SQLite avec trois tâches de démonstration attribuées au compte ST-V3-08. Sur ordinateur et mobile : trois cartes visibles, filtre « Terminées » ramenant une carte, CSV ne contenant que la ligne filtrée, filtre de date ramenant une carte, ouverture des événements et du zoom, absence de débordement horizontal du panneau. Captures inspectées après la dernière modification : `reports/design/ctc-poste-8-activite/`.
- **Limite de la recette :** la base institutionnelle contient zéro tâche. Les trois tâches ont été créées dans une copie `/tmp` uniquement. Aucune donnée, aucun mandat et aucune permission de la base institutionnelle n'ont été modifiés par cette recette.
- **Autres postes :** la matrice ci-dessus localise les pages et sources à enrichir. Les parcours complets des 19 comptes, la vérification des chiffres réels, des historiques, des exports, du mobile et des accès directs restent à réaliser. Aucun résultat global « 19 postes validés » n'est déclaré.

Ordre de travail pour la suite : GED et versions (10–12) ; réception (06) ; suivi des échéances (09) ; juridique et finances (13–16) ; communication et appui (17–19) ; coordination (01–05 et 08) ; logistique (07). Les données absentes doivent rester explicitement absentes à l'écran.

## 9. Contraintes de mise en œuvre

La matrice Phoenix et les 24 postes historiques ne fournissent aucun droit implicite à ces 19 postes. La recette des autres rôles exige des comptes de test avec des mandats réels ou des copies isolées clairement identifiées. Les modèles de rapports existants ne sont pas modifiés dans cette mission.

---

## 10. Sources vérifiées

`apps/governance/st_matrix.py`, `st_spaces.py`, `st_permissions.py`, `st_workday.py`, `st_status.py`, `st_operations.py`, `st_ged.py`, `st_legal.py`, `st_admin_dashboard.py`, `st_reports.py`, `st_report_models.py`, `activity_supervision.py`, `apps/reporting/{catalog,models,services,views}.py`, `api/v1/{st_views,st_report_views,st_ged_views,st_legal_views}.py`, `web/ctc_views.py`, `web/st_report_views.py`, `templates/ctc/app/app.html`, `templates/ctc/app/components/*`, `templates/static/js/{finance-workspace,legal-workspace,ged-workspace,communication-workspace,task-planning-workspace,contributions-workspace}.js`, et comptages Django sur `db.sqlite3`.

*Cette matrice est un audit du code et de la copie locale des données ; la recette exhaustive des 19 postes reste ouverte.*
