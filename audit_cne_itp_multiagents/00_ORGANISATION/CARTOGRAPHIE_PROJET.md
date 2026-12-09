# Cartographie de reconnaissance

Révision e610a29d, 23/11/2026. Reconnaissance CODE ; aucune parité ni disponibilité déduite de la présence d'un module.

| Surface | Entrées / sources | Données et contrôles |
|---|---|---|
| Public, authentification | config/urls.py, web/urls.py, templates/ | session, CSRF |
| Expert, SC et GT | templates/app/app.html, web/president_sc_views.py, api/v1/norms/, amendments/, meetings/ | Norme, NormeVersion, votes, PV, CTM/WG historiques et correspondances explicites |
| CTC historique | web/ctc_views.py, templates/ctc/app/, templates/ctc/composants/ | CTCMembership, TechnicalCell, CTCProcessus ; cinq étapes RECEPTION, GEOSPATIAL, MULTI_REVIEW, INDUSTRIAL, SIGNED_OUT |
| ST v3 | apps/governance/st_matrix.py, st_spaces.py, st_permissions.py, st_operations.py | 19 postes nominatifs, mandats actifs, coordination et quatre pôles ; ne pas assimiler aux 19 profils historiques |
| Réception administrative | st_admin.py, st_admin_models.py, api/v1/st_admin_views.py | pièces, réception, vote, accusé, révision |
| GED/indexation | st_ged.py, st_ged_models.py, st_files.py, api/v1/st_ged_views.py, templates/static/js/ged-workspace.js | code documentaire, fichier source, version, anomalie, confirmation du chef |
| Juridique ST | st_legal.py, st_legal_models.py, api/v1/st_legal_views.py | demandes, avis, décisions ; voie distincte de LegisticReview historique |
| Travail et finances ST | st_operations.py, st_operations_models.py, api/v1/st_views.py | PTN/FINANCE/WORK, révisions et confirmations |
| Rapports ST | st_reports.py, api/v1/st_report_views.py, apps/reporting/ | documents, modèles, exports, envoi ; contrôler droits et routage |
| Examens historiques | apps/validation/models.py, api/v1/validation/views.py, CTCReviewActionView et CTCMethodologyActionView | ISO, légistique, écologique, économique, chronogramme/scientifique, FEC |
| Pilotage | web/pilotage_views.py, templates/pilotage/ | réception, examen et transmission ; adoption/homologation/publication à distinguer |
| Phoenix | phoenix_models.py, phoenix_runtime.py, phoenix_services.py, phoenix_workflow.py, api/v2/, web/phoenix_views.py | moteur distinct, mandat + révision, pièces privées .phoenix_documents |
| Mobile Flutter | flutter_app/lib/features/ctc/, expert/, core/auth/ ; api/v1/mobile/ | JWT ; clone en cours, contrats et visibilité à vérifier séparément |
| Exploitation | config/settings.py, phoenix_backup.py, web/ctc_settings_views.py, deploy/update_prod.sh | SQLite WAL/IMMEDIATE par défaut, PostgreSQL possible, Redis facultatif, Celery eager sans broker |

## Fichiers partagés
Sources statiques : templates/static/. staticfiles/ est généré. web/static/dist/ conserve les ressources PWA historiques. Pas de build Node requis pour Django. Tailwind runtime ; les CDN de /app/ peuvent affecter les captures hors ligne.

## Tests et environnement
pytest.ini utilise config.settings_test ; tests/ et apps/ ; e2e exclus par défaut. Les tests live peuvent modifier la base : interdits contre l'instance locale réelle. pytest et Playwright importables dans mon_env lors de cette reconnaissance. Isolation additionnelle des médias, stockage privé, logs et DB nécessaire avant tests. Seule la migration préliminaire autorisée touche la base locale ; aucun essai métier n'y sera réalisé.

## Documentation héritée
react_docs/, docs/PLATFORM_DOCUMENTATION.md et docs/AUTH_FLOW.md décrivent en partie un front supprimé : fiabilité faible pour la cartographie actuelle. Les anciens rapports et ceux fournis dans le message ne remplacent pas une vérification actuelle.
