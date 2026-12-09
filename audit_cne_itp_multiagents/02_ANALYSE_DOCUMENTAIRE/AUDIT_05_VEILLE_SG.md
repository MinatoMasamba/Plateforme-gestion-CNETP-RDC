# AUDIT 05 — Expert de veille SG-ITP (`veille_sg`)

Audit en lecture seule. Niveaux CODE / TESTÉ / VISIBLE / NON TESTÉ / INDISPONIBLE / À ARBITRER.

## 1. Identification
- Agent 05, sous-rôle `veille_sg`. Rôle `ISO_EXPERT` + structure ≠ ACGT → `veille_sg` par repli (`web/ctc_views.py:56-60,140-146`).
- Pôle Analyse (`ctc_views.py:88-90`) ; pôle `expertise` dans la matrice (`st_matrix.py:39`).
- Aucun poste ST v3 ne porte `veille_acgt`/`veille_sg` (19 postes, `st_matrix.py:16-36`) ; rôle dérivable seulement via `CTCMembership(ISO_EXPERT)` + structure.
- Modules : `ctc_views.py`, `widget_traduction_iso.html`, `dashboard_module.html`, `assignations_view.html`, `norme_read.html`, `seed_ctc_postes.py`, `seed_official_structures.py`, `docs/NAVIGATION_CTC_WEB.md`.

## 2. Mission professionnelle
Consulter et analyser comparativement les références ; ne peut pas prendre une décision ISO réservée à `veille_acgt`.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Mapping ISO_EXPERT : ACGT→veille_acgt, sinon veille_sg | `ctc_views.py:56-60` | CODE |
| Mandat prioritaire sur adhésion legacy | `ctc_views.py:132-138,141-146,261` | CODE |
| `can_translate_iso` vrai pour les deux sous-rôles | `ctc_views.py:318-321` | CODE |
| Examens en attente visibles pour les deux | `ctc_views.py:450-470` | CODE |
| Décision ISO réservée `veille_acgt` (403 sinon) | `ctc_views.py:1250-1253,1271-1272` | CODE |
| Aucun canal alternatif d'écriture ISO | recherche `ISOReview`/`harmonization_notes` | CODE |
| Lecture de la norme (`CTCNormeReadView`) | `ctc_views.py:1601-1667` | CODE |
| Rôle absent de la matrice ST v3 | `st_matrix.py:16-36` ; `tests/test_st_matrix_v3.py:15-16` | CODE/TESTÉ |

## 4. Fonctionnalités manquantes
- Widget ISO non inclus dans le shell actif ; badge `can_translate_iso` dans `hero_header.html` orphelin.
- Consultation ISO dédiée (références/notes) indisponible : `norme_read.html` n'expose ni `iso_references` ni `harmonization_notes`.
- En mode mandat ST v3, la liste d'assignations est recalculée via `Tache` et écrase les examens analytiques (`ctc_views.py:686-700`).

## 5. Problèmes d'interface
- Le rôle ne voit ni formulaire ni bouton dans l'UI active (absence normale pour SG, mais problème pour ACGT).
- Documentation obsolète : `NAVIGATION_CTC_WEB.md:231-234` affirme que SG peut accepter/refuser, contredit par le serveur.

## 6. Bugs et incohérences
| # | Module | Comportement | Preuve | Gravité | Confiance |
|---|---|---|---|---|---|
| A05-01 | Attribution | 1er ISO_EXPERT par id → un SG peut être affectataire d'un examen indécidable → dossier bloqué MULTI_REVIEW | `ctc_views.py:153-180` ; `models.py:880-885` | P1 | Moyenne (CODE) |
| A05-02 | UI | Widget décisionnel orphelin (régression générale ISO) | `app.html:218` ; `dashboard_module.html` | P2 | Élevée |
| A05-03 | Résolution | Structure SG non identifiée positivement (repli par défaut) ; acronyme erroné bascule ACGT→SG | `ctc_views.py:56-60,261` | P2 | Élevée |
| A05-04 | Doc | `NAVIGATION_CTC_WEB.md:231-234` contredit le code | idem | P3 | Élevée |
| A05-05 | Données | Pas de poste ST v3 veille ; en mandat, sous-rôle effectif ne peut être veille | `st_matrix.py:72-93` ; `ctc_views.py:132-135` | P3 (À ARBITRER) | Élevée |

## 7. Permissions
- Contrôle serveur du sous-rôle effectif (`ctc_views.py:1271`) : un `veille_sg` reçoit 403 « Action réservée au poste chargé de cet examen ». **Interdiction légitime, pas un bug.**
- Limite : la résolution de sous-rôle peut être court-circuitée par un mandat Phoenix prioritaire (À ARBITRER).
- Aucune couverture de test nommée `veille_sg` trouvée.

## 8. Expérience utilisateur
Consultation seule de fait, sans surface dédiée : l'expert SG ne dispose pas d'un écran pour lire les références/notes ISO, seulement le lecteur de norme générique.

## 9. Recommandations
1. Réserver l'affectation `ISOReview` à un porteur ACGT ou prévoir une réattribution explicite (supprime A05-01).
2. Si le widget est réintroduit, séparer « consultation/note SG » et « décision ACGT », tout en conservant le contrôle serveur.
3. Corriger la documentation.
4. Rendre explicite la structure SG-ITP et signaler les acronymes inconnus.
5. Ajouter un test `veille_sg` (403) et un test ACGT (200).

## 10. Verdict individuel
**Fonctionnel avec réserves (rôle de consultation).** L'interdiction de décision pour SG est correctement appliquée côté serveur. Mais le parcours consultatif est incomplet (aucun écran dédié, widget orphelin) et l'attribution ISO peut piéger un SG. Aucun test exécuté par l'agent.
