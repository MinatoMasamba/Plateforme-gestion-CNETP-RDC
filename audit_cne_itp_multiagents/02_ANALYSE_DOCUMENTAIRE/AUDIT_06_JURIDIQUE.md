# AUDIT 06 — Expert juridique (`expert_juridique`)

Audit en lecture seule. Niveaux CODE / VISIBLE / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 06, sous-rôle `expert_juridique` (rôle legacy `LEGAL`), postes ST-V3-13/14, tous deux chefs du pôle ST-P3 (`apps/governance/st_matrix.py:29-30`, `st_legal.py:14`).
- Deux moteurs coexistent : (1) **avis juridiques ST v3** — `st_legal.py`, `st_legal_models.py`, `api/v1/st_legal_views.py`, `legal_view.html`, `legal-workspace.js` ; (2) **toilettage légistique legacy `LegisticReview`** — `apps/validation/models.py:17-42`, `api/v1/validation/views.py`, SPA `templates/app/app.html:4474-4768`.
- UI montée : `legal_view.html` inclus dans le shell (`app.html:189-190`). `console_legistique_ctc.html` et `hero_header.html` (seul usage de `can_legistique_ctc`) sont **orphelins**.

## 2. Mission professionnelle
Toilettage légistique : références juridiques, observations sur articles, propositions de correction, gestion des réserves, décisions autorisées, historique. Vérifier permissions, distinction avec les autres examens, cohérence ST v3 vs legacy.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Accès ST réservé aux co-chefs (mandat + expert + poste validé) | `st_operations.py:20-27` ; `st_legal.py:16-21` | CODE |
| Demande d'avis liée au dossier (objet, question, référence, priorité, échéance) | `st_legal.py:69-91` ; `st_legal_models.py:7-36` | CODE |
| Avis motivé : analyse ≥10 car., recommandation | `st_legal.py:94-118` ; `st_legal_models.py:39-64` | CODE |
| Recommandations FAVORABLE/RESERVE/COMPLEMENT/DEFAVORABLE | `st_legal_models.py:46-50` ; `legal_view.html:71-72` | CODE |
| Double contrôle (autre co-chef), anti-auto-confirmation, motif obligatoire | `st_legal.py:129-160` ; `tests/test_st_legal.py:74-86` | CODE/NON TESTÉ |
| Retour pour correction puis retransmission | `st_legal.py:104-118` | CODE |
| Clôture après réponse | `st_legal.py:163-176` | CODE |
| Pièces de réception et GED téléchargeables, `Cache-Control: private, no-store` | `st_legal_views.py:64-86,132-146` ; `st_legal.py:179-190` | CODE |
| Journal des actions juridiques + statistiques | `st_legal.py:41-57,193-227` ; `legal-workspace.js:155-168,118-137` | CODE |
| Gel plateforme bloque les écritures | `st_legal.py:72,96,131,165` ; `st_operations.py:30-32` | CODE |
| Édition du texte normatif → nouvelle `NormeVersion` | `api/v1/validation/views.py:285-303` ; `app.html:4474-4768` | CODE |
| Historique technique des modifications `LegisticReview` | `apps/core/ctc_audit.py:19-26,28-29,124-141` | CODE |

## 4. Fonctionnalités manquantes
| Besoin | Constat | Niveau |
|---|---|---|
| Observations structurées par article | Aucun champ article dans `STLegalOpinion` ni `LegisticReview` ; textes globaux | INDISPONIBLE |
| Références juridiques nommées (texte/article/version) | `source_reference` = demande reçue, pas base légale | INDISPONIBLE (structuré) |
| Propositions de correction / diff par article | Seulement retour d'avis ou réécriture globale | INDISPONIBLE |
| Cycle de vie des réserves (consignation, conditions, levée) | `RESERVE` n'est qu'un libellé ; pas d'entité réserve/levée | INDISPONIBLE |
| Rattachement de l'avis à la version examinée | Avis→demande→processus, sans FK `NormeVersion` | INDISPONIBLE |
| Justificatif propre à l'avis | Aucune route d'upload d'avis | INDISPONIBLE |
| Historique des examens unifié | Deux journaux séparés, non unifiés | INDISPONIBLE (partiel) |
| Effet de l'avis ST sur l'avancement CTC | Nul : `check_all_reviews` n'utilise que `LegisticReview` (`governance/models.py:874-892`) | À ARBITRER |
| Pagination/export du registre | Plafonds 250/300/200 sans pagination (`st_legal_views.py:93,95,106,156`) | INDISPONIBLE |
| Notification des co-chefs (avis à confirmer) | Aucune | INDISPONIBLE |

## 5. Problèmes d'interface
- Widget ST v3 monté (`app.html:189-190,400-405`), mais console CTC historique orpheline → `can_legistique_ctc` mort pour l'UI montée.
- Deux UI de toilettage aux publics différents : SPA `/app/` exige `is_ctc_staff`/superuser (`validation/views.py:131-132,232-238`), module ST v3 exige mandat v3.
- `dossier_url` fourni (`st_legal_views.py:72`) mais jamais utilisé par `legal-workspace.js` ; pas de bouton « ouvrir le dossier ».
- KPI incohérents avec les filtres (`open`, `confirmed`, `overdue`) (`st_legal_views.py:99-100` ; `legal-workspace.js:198-202`).
- Journal promis à la coordination (`legal_view.html:103`) mais réservé aux co-chefs (`st_legal_views.py:149-152`).
- Commentaire SPA codé en dur (`app.html:4754`).
- Action workday « Rendre l'avis juridique » pointe vers `#dossiers` au lieu de `#legal` (`st_workday.py:131-135,46-50`).
- CSRF : `CTCDashboardView` sans `ensure_csrf_cookie` ; POST possible 403 en session atypique (`web/ctc_views.py:926-955`).

## 6. Bugs et incohérences
| # | Gravité | Comportement | Preuve | Confiance |
|---|---|---|---|---|
| J06-01 | P1 | `validate-ctc` n'exige que `is_ctc_staff`/superuser, sans sous-rôle ni assignation ; un non-juriste peut valider | `api/v1/validation/views.py:64-66,121-132,269-310` | Élevée |
| J06-02 | P1/P2 | La bascule v3 retire `is_ctc_staff` (`st_operations.py:49-54`) dont dépend l'UI SPA/`validate-ctc` ; l'avis ST n'alimente pas `check_all_reviews` → impasse légistique après bascule | idem + `governance/models.py:874-892` | Élevée |
| J06-03 | P2 | Avis `RETURNED` réécrit sur le même enregistrement ; pas d'audit `STLegalOpinion` ni avant/après du texte | `st_legal.py:104-125` ; `ctc_audit.py:19-26` | Élevée |
| J06-04 | P2 | Indicateurs ≠ filtres (`open`, `confirmed`, `overdue`) | `st_legal_views.py:99-100` ; `legal-workspace.js:198-202` | Élevée |
| J06-05 | P2 | Journal juridique illisible par la coordination (scope `ctc_legal` absent des portées `st`/`st_pole`) | `st_legal_views.py:149-152` ; `st_spaces.py:138` ; `ctc_experts.py:170,183-186` | Élevée |
| J06-06 | P2 | `LegisticReviewViewSet` : `IsAuthenticated`, queryset global, comments/courriel exposés | `validation/views.py:64-66` ; `serializers.py:7-42` | Élevée (À ARBITRER) |
| J06-07 | P3 | Avis ST restreint aux normes LEGACY (`st_legal.py:35-38`) malgré mandat v3 ; Phoenix exclu | idem | Élevée |
| J06-08 | P3 | `dossier_url` jamais rendu | `st_legal_views.py:72` | Élevée |
| J06-09 | P3 | Plafonds silencieux sans pagination | `st_legal_views.py:93,95,106,156` | Élevée |
| J06-10 | P3 | `CO_CHIEFS` codé en dur vs `can_legistique_ctc` dérivé de ST-P3 | `st_legal.py:14` ; `st_matrix.py:89` | Élevée |
| J06-11 | P3 | Commentaire `validate-ctc` codé en dur | `app.html:4754` | Élevée |
| J06-13 | P3 | `average_days` gonflé par retransmission | `st_legal.py:204` | Moyenne |

Interdictions légitimes (à préserver) : auto-confirmation, décision d'un avis non SUBMITTED, modification d'une demande ANSWERED/CLOSED, clôture non répondue, écriture sous gel.

## 7. Permissions
- ST v3 : barrière service `actor_mandate` + code poste ∈ {ST-V3-13, ST-V3-14} (`st_operations.py:20-27` ; `st_legal.py:16-21`). Refus des GAF/autres pôles = légitime.
- API base `AdminBase` = `IsAuthenticated`, autorisation réelle dans le service (appelé aussi par retrieve/downloads/history).
- Téléchargements contraints à la demande/dossier, `no-store`.
- Legacy `LegisticReview` : `validate-ctc` = `is_ctc_staff`/superuser (J06-01) ; lecture ouverte à tout authentifié (J06-06) ; `IsLegist` ne vérifie pas le rôle juridique (`api/v1/permissions.py:181-191`).
- Séparation juridique/autres examens explicite côté service ST ; mais `check_all_reviews` dépend de `LegisticReview` (À ARBITRER).

## 8. Expérience utilisateur
Cas normal : demande → analyse/recommandation → transmission → confirmation par l'autre co-chef → clôture ; pièces et journal consultables (CODE ; couverture déclarée `tests/test_st_legal.py`, non rejouée). Cas incomplet/non autorisé/gel : refus explicites. Frictions : pas de lien dossier, KPI trompeurs, journal inaccessible à la coordination, et surtout **absence du toilettage structuré** (article/référence/réserve).

## 9. Recommandations
1. Trancher la propriété fonctionnelle ST v3 vs `LegisticReview` et aligner l'habilitation (ne pas dépendre de `is_ctc_staff` révoqué).
2. Unifier ou retirer les surfaces légistiques (montée, SPA, orphelines).
3. Structurer le toilettage (observation par article, base juridique, proposition, réserve/levée), rattaché à `NormeVersion`.
4. Versionner les avis et les tracer dans l'audit.
5. Corriger l'UI (KPI, lien dossier, pagination, commentaire éditable, workday).
6. Restreindre la lecture de `LegisticReview`, ajouter `ensure_csrf_cookie`, auditer `validate-ctc`.
7. Rejouer `tests/test_st_legal.py` et compléter `validate-ctc`/permissions.

## 10. Verdict individuel
**Partiellement fonctionnel.** Le registre d'avis juridiques ST v3 est réel, monté et sérieusement contrôlé (provenance, double contrôle, retour/correction, pièces privées, clôture, stats, journal). Mais le cœur du **toilettage** (observations par article, références structurées, propositions ciblées, réserves, version) est absent des deux moteurs, et la coexistence ST v3/legacy crée un risque P1. Aucun test ré-exécuté.
