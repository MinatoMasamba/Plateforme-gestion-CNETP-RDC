# AUDIT 15 — Cartographe BEAU (`sig_beau`)

Audit en lecture seule. Niveaux CODE / VISIBLE (capture/template) / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 15, sous-rôle `sig_beau` (rôle `CARTOGRAPHER`, structure BEAU), pôle Bureau d'Appui Technique et Numérique (`numerique`, `ctc_views.py:92`). Miroir comparé : `sig_ovd`.
- Mapping : `CARTOGRAPHER → {'BEAU':'sig_beau','OVD':'sig_ovd','None':'sig_beau'}` (`web/ctc_views.py:73-78`). Repli `None→sig_beau` (`:141-146,262`).
- Modules : `web/ctc_views.py`, `apps/governance/models.py` (étape `GEOSPATIAL`), `apps/validation/models.py` (aucune revue SIG), `templates/ctc/composants/serveur_sig.html` (orphelin), `template/ctc/app/app.html`, `apps/documents`, `apps/reporting/catalog.py` (S-SIG).

## 2. Mission professionnelle
Dépôt de cartes/fichiers, références cartographiques, consultation des couches, traitement SIG sous conditions.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Mappage BEAU/OVD/None | `ctc_views.py:73-78,141-146` | CODE |
| Privilège `can_upload_maps` (déclaratif) | `ctc_views.py:346-347,750` ; utilisé seulement `hero_header.html:104-107` (orphelin) | CODE |
| Étape `GEOSPATIAL` + champs `requires_sig/sig_completed_*/it_stored_at` | `governance/models.py:736-743,769-783` | CODE |
| Entrée conditionnelle `mark_intake_validated` | `governance/models.py:857-865` | CODE |
| Sortie `mark_sig_completed` (définie) | `governance/models.py:867-872` | CODE (jamais appelée) |
| Filtre/badge GEOSPATIAL côté dossiers | `dossiers_view.html:28,117-121` | VISIBLE |
| Dépôt générique `DocumentFile` | `apps/documents/models.py:8-96` ; `api/v1/documents/views.py:12-52` | CODE |
| Type de rapport `S-SIG` (documentaire) | `reporting/catalog.py:71,29` | CODE |
| Aveu d'absence SIG 3D | `parametres_module.html:77` | VISIBLE |

## 4. Fonctionnalités manquantes
1. Moteur SIG réel (GeoServer/PostGIS/MapLibre) — absent ; aucune dépendance geo (`requirements.txt`). INDISPONIBLE.
2. Modèle de couches/références cartographiques — absent. INDISPONIBLE.
3. Upload de cartes (shapefile/GeoJSON/KML) — `serveur_sig.html:79-92` sans handler ; aucun endpoint. INDISPONIBLE.
4. Modèle `GeospatialReview` — absent (`validation/models.py` = 5 modèles). INDISPONIBLE.
5. Action serveur de clôture SIG — `mark_sig_completed()` sans appelant. INDISPONIBLE.
6. Distinction fonctionnelle BEAU/OVD — libellé/template seulement. INDISPONIBLE.
7. Module SIG monté dans l'UI — pas de `view-sig`, composant orphelin. INDISPONIBLE.
8. Tests SIG/géospatial — aucun. NON TESTÉ.
9. Filtrage des dossiers GEOSPATIAL par cartographe — `dossiers` legacy = tous les processus (`ctc_views.py:702-711`). INDISPONIBLE.

## 5. Problèmes d'interface
- Aucune entrée de navigation SIG (`ctc_views.py:363-412`) ; doc annonce un widget (`NAVIGATION_CTC_WEB.md:260`).
- Aucun conteneur `view-sig` (`app.html:138-287`).
- Dashboard générique pour `sig_beau/sig_ovd`.
- « Mes Assignations » : dossiers GEOSPATIAL en simple « Traitement CTC », action limitée à « Lire » (`ctc_views.py:597-612` ; `dossiers_view.html:145-206`).
- `serveur_sig.html` fictif (placeholder GeoServer/PostGIS, `sig_layers` jamais fourni, bouton sans action).
- `parametres_module.html:77` signale honnêtement l'absence 3D, mais rien sur le SIG 2D.

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| B1 | P1 | Impasse : dossier `requires_sig=True` entre en GEOSPATIAL, ne peut en sortir (`mark_sig_completed` jamais appelé), examens bloqués hors MULTI_REVIEW, transmission exige INDUSTRIAL | `governance/models.py:857-872` ; `ctc_views.py:1276-1277,1354-1364` | Élevée |
| B2 | P1 | Le rôle cartographe n'a aucun module pour exercer sa mission (composant orphelin supprimé `e610a29d`) | `app.html` ; `dashboard_module.html` | Élevée |
| B3 | P2 | Aucun contrôle serveur de permission sur le dépôt de cartes ; `DocumentFile` = IsAuthenticated | `ctc_views.py:347` ; `api/v1/documents/views.py:17` | Élevée |
| B4 | P2 | BEAU/OVD non différenciés ; étape visible aussi par `it_btc/it_sg_itp` | `serveur_sig.html:105` ; `ctc_views.py:416-424,702-711` | Moyenne-haute (À ARBITRER) |
| B5 | P2 | Doc/code divergent (widget SIG, actions GEOSPATIAL) | `NAVIGATION_CTC_WEB.md:260,285,359` | Élevée |
| B6 | P3 | Composant SIG non fonctionnel même monté | `serveur_sig.html:20,31,37-68,90-92` | Élevée |
| B7 | P3 | `it_stored_at` jamais renseigné | `governance/models.py:780-783` ; `admin.py:394` | Élevée |
| B8 | P3 | Aucun test SIG | grep tests | Élevée |
| B9 | P3 | `S-SIG` suggère un outil inexistant | `reporting/catalog.py:71` | Moyenne |

Absence normale : pas de moteur SIG tiers (hors périmètre possible). Bug : étape affichée sans issue, composant retiré sans remplacement, `mark_sig_completed` mort, doc trompeuse.

## 7. Permissions
- `can_upload_maps` calculé (`ctc_views.py:347`) mais **aucun contrôle serveur** (pas d'endpoint, pas de route SIG).
- Lecture dossiers GEOSPATIAL : `sig_beau`, `sig_ovd`, `it_btc`, `it_sg_itp`, coordonnateurs (`:416-424`).
- Pas de filtrage par sous-rôle en legacy (`:702-711`) ; pas d'affectation nominative SIG.
- Distinction BEAU/OVD côté serveur inexistante.
- Upload générique ouvert à `IsAuthenticated` (`api/v1/documents/views.py:17`).

## 8. Expérience utilisateur
Dashboard générique sans carte/couche/dépôt ; aucune entrée menu SIG ; dossiers GEOSPATIAL sans action ; composant prototype orphelin ; les deux profils BEAU/OVD ont une expérience identique. Mission structurellement inexécutable.

## 9. Recommandations
1. Trancher le périmètre SIG (retirer GEOSPATIAL/`requires_sig` ou l'implémenter).
2. Créer une action serveur de clôture SIG protégée (423/403/étape/idempotence/AuditLog/notification).
3. Décider du modèle de revue (`GeospatialReview` ou avis sur `CTCProcessus`).
4. Modéliser `MapLayer`/`GeospatialDocument` (type, fichier, format, emprise, SRID, version, auteur, norme, statut) avec stockage privé et contrôle.
5. Permissions serveur réelles sur upload/lecture ; restriction au sous-rôle.
6. Distinguer BEAU/OVD (nature de couche ou affectation) ou documenter que la distinction est organisationnelle.
7. Filtrer les dossiers LEGACY par rôle.
8. Remonter ou supprimer `serveur_sig.html`/`hero_header.html` CTC.
9. Tests (requires_sig→GEOSPATIAL, clôture, 403, 400/409, upload) ; mettre à jour la doc.

## 10. Verdict individuel
**Non fonctionnel / bloqué.** Aucun module SIG monté, aucun modèle de couches/données, aucun contrôle serveur ; l'étape `GEOSPATIAL` est un cul-de-sac P1 dès que `requires_sig=True`, et la documentation promet un dépôt/consultation qui n'existe pas.
