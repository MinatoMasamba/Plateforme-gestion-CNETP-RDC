# ANOMALIES CONSOLIDÉES

Consolidation des 19 rapports individuels et des 6 audits transversaux. Doublons regroupés ; faux positifs écartés. Preuves renvoyant aux fichiers `AUDIT_XX` et au code. Niveaux de preuve : CODE / TESTÉ (voir `06_PREUVES`) / VISIBLE / NON TESTÉ. Confiance : É (élevée), M (moyenne), F (faible).

## P0 — Critique

| ID | Titre | Rôle(s) | Module/page | Attendu | Observé | Preuve | Repro | Conf. | Recommandation |
|---|---|---|---|---|---|---|---|---|---|
| C-P0-01 | Amendements publics : PII exposée sans authentification | 12, Transv. Permissions | `api/v1/public` list/retrieve/pending_review | Accès réservé / champs PII protégés | `get_permissions` = `AllowAny` aussi pour actions non listées ; `get_queryset` non filtré ; sérialiseur expose email/notes | `api/v1/public/views.py:25-30,40-52,111-121` ; `serializers.py` ; sonde `test_public_anonymous_exposes_synthetic_email` (TESTÉ) | GET `/api/v1/public-amendements/` et `/pending_review/` anonymes | É | Restreindre et filtrer ; FK réviseur |
| C-P0-02 | Transmission au Pilotage : transition incompatible + non atomique | 01, 13, Transv. Parcours | `CTCTransmitPilotageView` / `mark_signed_out` | Passage fiable vers Pilotage | `transition_to('PILOTAGE_REVIEW')` appelé depuis INTERNAL_REVIEW/CTM_REVIEW → `ValueError` ; vue non atomique → état à moitié écrit, notifications non envoyées | `governance/models.py:894-903` ; `norms/models.py:190-215` ; `ctc_views.py:1343-1391` (CODE/NON TESTÉ) | Transmettre un dossier INDUSTRIAL | M-É | Rendre atomique et aligner les transitions |
| C-P0-03 | Étapes 3 (examens) et 4 (FEC) sans interface montée | 04,06,07,09,10,13, Transv. UI/Parcours | `templates/ctc/composants/*` orphelins | Formulaire de décision accessible | Widgets orphelins ; ancres `widget-*` inexistantes ; `dossiers_view` sans action MULTI_REVIEW/INDUSTRIAL | `app.html` ; `dashboard_module.html:268` ; `dossiers_view.html` ; grep includes (CODE/VISIBLE) | Se connecter en `veille_acgt`, `economiste_foner`, `liaison_fec` | É | Remonter les widgets ou créer une vue examen dédiée |
| C-P0-04 | Transmission au Pilotage sans bouton accessible | 01, Transv. Parcours | `hub_routage_documentaire.html` | Action UI | Composant non inclus ; aucun bouton de transmission | `hub_routage_documentaire.html:21-24,56` ; grep (CODE/INDISPONIBLE) | Chercher « Transmettre » dans le shell | É | Monter le hub ou un bouton |

## P1 — Majeur

| ID | Titre | Rôle(s) | Module | Attendu | Observé | Preuve | Conf. | Recommandation |
|---|---|---|---|---|---|---|---|
| C-P1-01 | Décision finale structurellement bloquée (409) | 01,02 | `CTCValidationActionView` | Valider un dossier après examens | 409 « circuit de commentaire du chef du pôle 1 » ; `validated_at` jamais posé | `ctc_views.py:1576-1580,1585` | É | Raccorder le circuit ou documenter l'exception |
| C-P1-02 | Deux chemins de validation d'introduction aux effets différents | 01,02, Transv. Parcours | Dossiers vs Coordination | Toujours créer les examens | `/validation/` appelle `mark_intake_validated` sans `_initialize_ctc_reviews` | `ctc_views.py:1490-1491` vs `:1573-1574` | É | Unifier sur un service unique |
| C-P1-03 | Transmission sans consolidation/validation + états périmés | 01,13 | `CTCTransmitPilotageView` | Exiger consolidation/validation/FEC APPROVED | Ne vérifie ni `consolidation_completed_at` ni `validated_at` ni `status=='APPROVED'` ; `industrial_completed_at` non remis à None après refus | `ctc_views.py:1357-1370,1327-1329` ; `models.py:887-891` (sondes TESTÉES) | É | Recalculer les états et durcir les prérequis |
| C-P1-04 | SIG : impasse `GEOSPATIAL` | 15,16 | `mark_sig_completed` | Sortie d'étape | `mark_sig_completed` sans appelant ; aucun endpoint/widget | `governance/models.py:857-872` ; `ctc_views.py:1276` | É | Retirer l'étape ou exposer une action protégée |
| C-P1-05 | Aucun module SIG monté (régression `e610a29d`) | 15,16 | `serveur_sig.html` | Dépôt/consultation cartographique | Composant orphelin, pas de `view-sig`, pas de modèle de couches | `app.html` ; `serveur_sig.html` ; git (CODE) | É | Décider du périmètre SIG |
| C-P1-06 | Revues spécialisées non attribuables en ST v3 | Transv. Parcours | `_initialize_ctc_reviews` | Titulaires affectés | `CTCMembership` vide en prod ; aucun poste analytique dans la matrice ; `expert=expert` bloque | `ctc_views.py:153-223,465-467` ; `st_matrix.py:16-36` | M-É | Trancher LEGACY/v3 et l'affectation |
| C-P1-07 | Juridique v3 non raccordé à la sortie CTC | 06, Transv. Parcours | `STLegal*` vs `LegisticReview` | Avis v3 alimente `check_all_reviews` | Deux modèles ; le circuit monté n'écrit pas `LegisticReview` | `st_legal.py` ; `governance/models.py:874-892` | É | Raccorder ou unifier |
| C-P1-08 | Approbation de demande sans effet réel | 03 | `CTCOperationalRequest` | Ouvrir un droit temporaire | `permission_granted:False`, aucun consommateur | `ctc_views.py:1137-1145` ; `models.py` | É | Implémenter le droit ou reformuler |
| C-P1-09 | Arbitrage des retards non opérant | 01,02, Transv. Permissions | `delays_view` / `can_arbitrate_delays` | Relance/réallocation tracée | Aucune route d'arbitrage ; « Décider » → `#dossiers` | `delays_view.html:23` ; absence `web/urls.py` | É | Créer le service ou renommer l'écran |
| C-P1-10 | Suppléance/délégation de l'adjoint absente | 02, Transv. Permissions | Coordination | Mandat de suppléance daté | Délégation Phoenix non propagée ; adjoint = clone du principal | `st_matrix.py:72-93` ; `phoenix_services.py:134-138` | É | Trancher la hiérarchie et brancher |
| C-P1-11 | `IsCTCCoordinator` ≡ membre CTC (régime legacy) | Transv. Permissions | `api/v1/permissions.py` | Réservé aux coordonnateurs | `is_ctc_staff` suffit (paiements, amendements, experts, norms…) | `api/v1/permissions.py:22-34` | É | Vraie vérification de rôle |
| C-P1-12 | Instruction de production créable par tout membre CTC | 01, Transv. Permissions | `ctc_instruction_create` | Réservé aux rôles habilités | Seul `CTCMembership.exists()` | `ctc_views.py:1722-1723` | É | Restreindre aux rôles de direction |
| C-P1-13 | `set_step` saute des étapes (homologation/publication) | Transv. Permissions | `api/v1/validation` | Capacité Phoenix requise | Membre CTC → n'importe quel `status` | `validation/views.py:312-338` | É | Exiger `HOMOLOGATION`/`PUBLICATION` |
| C-P1-14 | Restauration non opérationnelle | 18,19 | `phoenix_backup` / `deploy` | Reprise après sinistre testée | Seule restitution de contrôle interne ; pas d'outil/runbook | `phoenix_backup.py:66-79` ; `deploy/update_prod.sh` | É | Outil + test + runbook |
| C-P1-15 | `update_prod.sh` : copie SQLite en WAL, poursuite sans sauvegarde, `backups/` non ignoré | 18,19 | `deploy/update_prod.sh` | Sauvegarde fiable | `cp` simple ; continue si `pg_dump` absent ; préflight bloque | `deploy/update_prod.sh:25,42-66,84-89` | É | `sqlite3 .backup`, arrêt si échec, gitignore |
| C-P1-16 | `veille_sg` affecté mais décision ISO 403 | 04,05, Transv. Parcours | `CTCReviewActionView` | Cohérence affectation/rôle | Attribution au 1er ISO_EXPERT ; décision exige `veille_acgt` | `ctc_views.py:153-181,1251,1271` (sonde TESTÉE) | É | Filtrer ACGT ou autoriser SG |
| C-P1-17 | `.env` actif affaiblit la sécurité (ALLOWED_HOSTS=*, SSL off) ; Docker ignore `.env.production` | 19 | config | HTTPS forcé en prod | Valeurs de dev chargées par Docker | `.env:16-20` ; `docker-compose.yml:26-27` | É | Trancher l'environnement de prod |

## P2 — Modéré

| ID | Titre | Rôle(s) | Preuve | Conf. |
|---|---|---|---|---|
| C-P2-01 | Repli legacy sans mandat après bascule (contournement séparation) | Transv. Permissions | `ctc_views.py:132-138` (TESTÉ) | É |
| C-P2-02 | `code_lookup`/`code_check` sans `actor()` (fuite référentiel) | 17, Transv. Permissions | `api/v1/st_ged_views.py:361-381` | É |
| C-P2-03 | `LegisticReview` lisible par tout authentifié | 06, Transv. Permissions | `validation/views.py:65,129` | É |
| C-P2-04 | `IsLegist` ne vérifie pas le rôle légiste | 06, Transv. Permissions | `api/v1/permissions.py:181-191` | É |
| C-P2-05 | Approbation mobile sans commentaire + AuditLog dupliqué/mal formé (web) | 03 | `mobile/ctc_views.py:346-357` ; `ctc_views.py:1142-1145` | É |
| C-P2-06 | Aucune notification vers l'opérateur de saisie (poste 11) | 03 | `st_admin.py:54-60,206` | É |
| C-P2-07 | Bordereau de transmission absent | 03,17 | `st_admin_models.py:12-38` | É |
| C-P2-08 | Pièces VOTE/PROJECT et vote non revérifiés à l'indexation | 17 | `st_ged.py:109-127,218-224` | É |
| C-P2-09 | Métadonnées GED libres incohérentes (sc/group/tome/vote_date) | 17 | `st_ged.py:194-221` | É |
| C-P2-10 | Faux positif « À surveiller » multi-versions | 17 | `st_ged.py:631,640-646` | É |
| C-P2-11 | Champ « Version » décalé (v précédente / vide) | 17 | `st_ged.py:200,238-241` | É |
| C-P2-12 | Indexation possible après confirmation (pas de blocage) | 17 | `st_ged.py:130-136` | É |
| C-P2-13 | `STATUT INDEXATION_TERMINEE` avant confirmation P2 | 17 | `st_status.py:68-75` | M |
| C-P2-14 | Téléchargement de la préparation d'un collègue | 17 | `api/v1/st_ged_views.py:334-354` | M |
| C-P2-15 | Refus d'examen sans motif obligatoire | 04,07,09,10 | `ctc_views.py:1279-1286` | É |
| C-P2-16 | Méthodologie sans garde d'étape (modifiable après INDUSTRIAL) | 08,10 | `ctc_views.py:1168-1243` (sonde TESTÉE) | É |
| C-P2-17 | Statut `COMPLETED` ne clôt pas et sort de la file | 10 | `validation/models.py:132-134` (sonde TESTÉE) | É |
| C-P2-18 | Aucun titulaire SCIENTIFIC/ENVIRONMENTAL → dossiers bloqués | 07,10 | `ctc_views.py:167-205` | É |
| C-P2-19 | Interface économique absente (matrice, hypothèses, pièces, calcul) | 09 | `validation/models.py:91-113` | É |
| C-P2-20 | GAF : montants fictifs sans label + boutons inertes + pas de saisie UI | 11 | `financial_module.html` | É |
| C-P2-21 | Grand livre réel non exposé (UI = lignes de l'auteur) | 11 | `api/v1/st_views.py:131-150` ; `st_operations.py:123-134` | É |
| C-P2-22 | Justificatifs financiers non rattachables aux écritures ST | 11 | `st_operations_models.py:41-58` | É |
| C-P2-23 | Communication : modules placeholder + permissions asymétriques | 14 | `app.html:210-214` ; `dispatch_services.py:32-37` | É |
| C-P2-24 | Enquête : deux failles P0 déjà listées + sources de vérité non synchronisées | 12 | voir C-P0-01 ; `norms/models.py:196` | M |
| C-P2-25 | FEC : écran supprimé + conclusions non transmises | 13 | voir C-P0-03 ; `governance/models.py:894-903` | É |
| C-P2-26 | Scopes d'audit incohérents (`ctc/ctm/ctc_legal` vs `st/st_pole/system`) → audit croisé vide | Transv. Traçabilité | `st_spaces.py:134-140` ; `ctc_audit.py:74` | É |
| C-P2-27 | Avis juridiques invisibles dans la traçabilité générale | 06, Transv. Traçabilité | `st_legal.py:45,55` | É |
| C-P2-28 | Votes non journalisés | Transv. Traçabilité | `meetings/views.py:372-380` | É |
| C-P2-29 | Mandat/poste non journalisé dans les AuditLog ST | 02, Transv. Traçabilité | `st_admin.py:37-39` ; `st_ged.py:79-82` | É |
| C-P2-30 | Référentiels SC multiples + code fantôme `SC-ETR` | Transv. Conformité | `st_ged.py:16` ; `catalogue.py:7-12` ; `phoenix_reference.json` | É |
| C-P2-31 | Sous-rôles CTC réutilisés comme identifiants ST v3 (contredit REFERENTIEL_PHOENIX) | Transv. Conformité | `st_matrix.py:20-35` ; `REFERENTIEL_PHOENIX.md:80,108` | É |
| C-P2-32 | Collision `expert_juridique`/`gaf`/etc. entre pôles | 06, Transv. Conformité | `ctc_views.py:61,68` ; `st_matrix.py:29-35` | É |
| C-P2-33 | `can_admin_system` divergent (chef P4) ; `it_btc` hors matrice | 18 | `st_matrix.py:34,40,90` (TESTÉ) | M-É |
| C-P2-34 | `can_grand_livre` écrasé par pôle ST-P3 | 11 | `ctc_views.py:339-340,353-354` | M |
| C-P2-35 | Dépendances `blocked_by` non exploitées ; planification placeholders | 08 | `app.html:177-188` ; `st_status.py:37-55` | É |

## P3 — Mineur (échantillon consolidé)
- Filtres `disabled`, échéance factice (`ctc_requests_module.html:4-5`).
- Typographie mobile forcée, tableaux sans défilement, `alert()` au lieu de toasts, `aria-expanded` manquant (Transv. UI).
- Dérive palette (`--ui-accent:#2563eb`, violets) vs `#0095c9/#fff24b/#db3832` (Transv. UI).
- QR traçabilité sans périmètre (`ctc_views.py:1674-1691`).
- `ctc_copil_rapport` seulement `login_required` (`ctc_views.py:1765-1773`).
- Documentation obsolète (pytest absent, widgets montés, réunions placeholder, numérotation 18/19/20/24).
- Templates legacy orphelins à montants divergents.
- `django.log` sans rotation ; `except Exception` nombreux.
- Composants app/components orphelins (`access_lock`, `ctm_detail_modal`, `placeholder_view`).
- `codeUniqueness` fail-open JS ; reprise par un collègue impossible (GED).

## Faux positifs écartés
- 409 de décision finale : refus volontaire explicite (à arbitrer, pas un bug de permission).
- Refus 403 de `veille_sg` sur décision ISO : interdiction légitime (le bug est l'affectation, C-P1-16).
- Absence de moteur SIG 3D, montants financiers de démonstration : absences déclarées (mais signalées sans label pour le financier).
- Refus d'auto-confirmation, d'écriture après introduction, de suppression : contrôles légitimes à préserver.
