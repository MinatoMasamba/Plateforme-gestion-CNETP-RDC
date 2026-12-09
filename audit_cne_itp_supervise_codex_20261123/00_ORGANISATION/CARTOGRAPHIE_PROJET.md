# Cartographie du projet examiné

Campagne e610a29d du 23/11/2026 ; différentiel des trois commits de réunions jusqu’à5b5f18e7 relu le 25/11. Les principaux fichiers CTC/GED/enquêtes/validation/backup cités sont inchangés. Les nouveaux parcours de réunion ne sont pas recettés par les anciennes captures.

| Surface | Sources et entrées | Contrôles/données |
|---|---|---|
| Authentification et pages publiques | config/urls.py, web/urls.py, templates/ | Session + CSRF ; mobile JWT |
| Expert, GT et SC | templates/app/app.html, web/president_sc_views.py, API v1 norms/amendments/meetings | Norme, versions, votes/PV ; structures historiques CTM/WG à distinguer des SC/GT cibles |
| CTC historique | web/ctc_views.py, templates/ctc/app/ | 19 profils dérivés de CTCMembership et parfois structure ; cinq étapes CTCProcessus |
| ST v3 | st_matrix.py, st_spaces.py, st_permissions.py, st_operations.py | 19 postes nominatifs, mandats et politique ST ; coordination + quatre pôles |
| Réception administrative | st_admin.py, st_admin_models.py, api/v1/st_admin_views.py | Réception, pièces PROJECT/VOTE/REPORT, révision, accusé |
| GED | st_ged.py, st_ged_models.py, st_files.py, api/v1/st_ged_views.py, ged-workspace.js | Sources privées, codes, versions, anomalies, confirmation documentaire |
| Juridique ST | st_legal.py, st_legal_models.py, api/v1/st_legal_views.py, legal_view.html | Avis, réserves, retours et contrôle indépendant ; distinct de LegisticReview |
| Examens historiques | apps/validation/models.py, api/v1/validation/views.py, vues CTCReview/Methodology/Industrial | ISO, légistique, écologie, économie, chronogramme/scientifique et FEC |
| Finance et rapports | st_operations.py, api/v1/st_views.py, apps/payments/, apps/reporting/, st_reports.py | Écritures versionnées/confirmées, habilitations reporting, exports |
| Communications | apps/messaging/dispatch_*, api/v1/messaging/dispatch_views.py | Destinataires confirmés, pièce et idempotence, dépôt/SMTP/lecture distincts |
| Pilotage | web/pilotage_views.py, templates/pilotage/ | Réception et décisions selon rôle ; pas équivalence réception/adoption |
| Phoenix | phoenix_models/runtime/services/rules/workflow.py, api/v2/, web/phoenix_views.py | Moteur distinct ; mandat, habilitation, périmètre et révision ; pièces privées |
| Flutter | flutter_app/lib/features/ctc/, expert/ ; API /api/v1/mobile/ | Clone partiel ; aucun certificat de parité ou hors-ligne |
| Exploitation | phoenix_backup.py, ctc_settings_views.py, config/settings.py, deploy/update_prod.sh | SQLite WAL/IMMEDIATE par défaut ; PostgreSQL/Redis possibles, non éprouvés ici |

Sources statiques : templates/static/. Ne pas modifier staticfiles/ généré. web/static/dist conserve encore des ressources PWA. Pas de build Node requis pour la surface Django. Les CDN et services externes ont été exclus des essais synthétiques.

Les apps/*/views.py vides ne prouvent pas une fonction absente : examiner api/v1/. `api/v2/` est l’organisation Phoenix, pas une version plus récente du mobile. Documentation React héritée (`react_docs/`, PLATFORM_DOCUMENTATION.md, AUTH_FLOW.md) exclue de la carte actuelle.

Les tests pytest et Playwright étaient disponibles le 23/11 ; aucun constat « pytest absent » de l’autre environnement n’a été repris. Les tests live n’ont pas visé la base réelle. Les agrégats de celle-ci ont été lus en mode SQLite lecture seule.
