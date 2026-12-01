# Inventaire des audits et documents exploités

Date de référence : 30 novembre 2026.
Dépôt : `MinatoMasamba/Plateforme-gestion-CNETP-RDC`.

## Documents réellement disponibles et exploités

| Source | Emplacement | Nature | Exploité |
|---|---|---|---|
| Rapport d'audit fonctionnel — Plateforme CNE-ITP | `/root/downloads/Rapport_Audit_Fonctionnel_Plateforme_CNE-ITP_2026-11-28.pdf` | Audit statique, 77 fonctionnalités / 10 domaines, commit `ce889cd` | Oui (texte extrait) |
| Recueil des captures de démonstration | `/root/downloads/Recueil_Captures_Demo_CNE-ITP_2026-11-28.pdf` | Preuves visuelles 28/11 | Inventorié |
| Recueil des captures LIVE | `/root/downloads/Recueil_Captures_LIVE_CNE-ITP_2026-11-29.pdf` | Preuves visuelles 29/11 | Inventorié |
| Correspondance points / captures | `/root/downloads/Correspondance_Points_Captures_CNE-ITP_2026-11-28.pdf` | Correspondance | Inventorié |
| Dossier démo (1 capture / point) | `/root/downloads/Dossier_Demo_Une_Capture_Par_Point_2026-11-28.pdf` | Preuves | Inventorié |
| Archive démonstration complète | `/root/downloads/CNE-ITP_Demonstration_Complete_2026-11-29.zip` | Rapport + captures | Inventorié |
| Captures LIVE (arborescence) | `/root/downloads/Captures_Live_Demo_CNE-ITP/` | Captures public/expert/ctc/pilotage | Inventorié |
| `norme_lecture.pdf` | dans le zip, `Captures_Existantes/reports_e2e/` | Lecteur normatif | Inventorié |
| Audits internes dépôt | `docs/AUDIT_BETA_EXPERT.md`, `docs/AUDIT_DASHBOARD_CTC_ACTION.md`, `docs/AUDIT_FLUTTER_ESPACE_EXPERT.md`, `AUDIT_PARITE_UI_UX.md` | Audits ciblés | Inventorié |
| Rapports de tests/parcours | `RAPPORT_TESTS_E2E.md`, `RAPPORT_PARCOURS_UTILISATEURS.md` | Recette | Inventorié |

## Synthèse de l'audit fonctionnel du 28/11/2026

- Périmètre : 77 fonctionnalités, 10 domaines.
- PRÉSENT : 39 (51 %).
- PARTIEL : 29 (38 %).
- ABSENT : 9 (12 %).
- La note de synthèse mentionne « environ 88 % présentes au moins partiellement ».
- 4 risques critiques confirmés (voir `../02_CONSOLIDATION_AUDITS/ANOMALIES_P0.md`).

## Constat méthodologique

L'audit du 28/11 est un audit **statique** (lecture du code, sans exécution).
Les statuts doivent donc être re-vérifiés par exécution, conformément à la
hiérarchie des sources de la mission.
