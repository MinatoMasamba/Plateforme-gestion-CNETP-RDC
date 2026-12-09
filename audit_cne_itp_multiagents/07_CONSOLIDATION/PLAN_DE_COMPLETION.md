# PLAN DE COMPLÉTION — CNE-ITP

Établi à partir des 19 audits individuels, des 6 audits transversaux et du `RAPPORT_GENERAL_AUDIT_CNE_ITP.md`. Objectif : amener la plateforme d'un état **partiellement exploitable** à un état **prêt pour les opérations vérifiées**, par lots séquencés, chacun avec des critères d'acceptation mesurables.

Ce plan ne remplace pas les décisions institutionnelles : les arbitrages de `07_CONSOLIDATION/POINTS_A_ARBITRER.md` conditionnent plusieurs lots (voir Lot 0).

---

## 1. Principes directeurs

1. **Sécuriser avant d'ouvrir** : aucun lot fonctionnel n'est exposé avant la clôture des P0 de sécurité.
2. **Ne pas étendre ce qui est déjà solide** : conserver et brancher le moteur ST v3 (réception, GED, mandats) plutôt que le réécrire.
3. **Une étape, une responsabilité, une interface** : chaque transition du circuit doit avoir un acteur, un écran monté et une preuve serveur.
4. **Trancher LEGACY vs ST v3 tôt** : les développements ne doivent pas renforcer deux circuits concurrents.
5. **Aucune fonction annoncée sans écran monté** : les placeholders et composants orphelins sont soit branchés, soit retirés.
6. **Preuve obligatoire** : chaque lot livre tests + capture + trace d'audit.

## 2. Indicateurs de l'état actuel (référence)

- 4 P0, 17 P1, 35 P2 ouverts (`ANOMALIES_CONSOLIDEES.md`).
- 19 rôles étudiés, **0 validé par un parcours de bout en bout**.
- Suite ciblée : 129 passed / 1 failed ; 15 sondes passées.
- Rôles réellement opérationnels : 03 (réception), 17 (GED) avec réserves ; 06 (avis) partiel.

**Cible de fin de plan** : 0 P0, 0 P1 ouvert ; parcours T0→T7 testé de bout en bout (au moins un chemin) ; 19 rôles couverts par un scénario automatisé ; restauration testée ; documentation alignée.

---

## 3. Lot 0 — Décisions et sécurité immédiate (bloquant)

**But** : lever les ambiguïtés institutionnelles et fermer les risques immédiats avant tout développement visible.

| Tâche | Réf. | Livrable | Critère d'acceptation |
|---|---|---|---|
| Trancher le circuit cible (LEGACY / ST v3 / coexistence) | A1, A14 | Note de décision signée | Périmètre de développement unique défini |
| Trancher décision finale, transmission, arbitrage, suppléance | A2, A3, A4, A5 | Décisions actées | Chaque action a un propriétaire et un statut attendu |
| Trancher SIG, BEAU/OVD, ACGT/SG, FEC ST v3, juridique | A7, A8, A9, A10, A11 | Décisions actées | Build/abandon explicite par module |
| Trancher référentiel SC et sous-rôles ST v3 | A14, A15 | Référentiel canonique unique | Une seule liste SC, identifiants non réutilisés |
| **Sécurité `.env` production** | C-P1-17 | `.env.production` de référence ; `ALLOWED_HOSTS` nominatif ; `SECURE_SSL_REDIRECT`, cookies sécurisés, HSTS | `manage.py check --deploy` sans avertissement critique ; Docker ne charge plus le `.env` de dev |
| Restreindre l'API amendements publics | C-P0-01 | Permissions + filtrage PII + FK réviseur | Test anonyme → 401/403 ; aucun PII en clair |

> Point d'attention `.env` : le fichier local contient `ALLOWED_HOSTS=*` et les options SSL/cookies désactivées. Ne pas le modifier en place pour la prod ; aligner le déploiement sur `.env.production` et documenter la séparation dev/prod. Aucun secret ne doit être commité.

---

## 4. Lot 1 — Sécurisation et fiabilité du socle (P0 restants)

| Tâche | Réf. | Modules | Critère d'acceptation |
|---|---|---|---|
| Rendre la transmission Pilotage atomique et compatible avec les statuts réels | C-P0-02 | `CTCTransmitPilotageView`, `governance/models.py` | Transaction unique ; pas d'état partiel ; notifications après commit ; test nominal + échec |
| Monter un bouton/écran de transmission accessible | C-P0-04 | `space_home`, hub | Transmission réalisable depuis l'UI ; capture |
| Décider et appliquer le sort des interfaces d'examen/FEC | C-P0-03 | `templates/ctc`, `ctc_views.py` | Soit widgets remontés, soit vue examen unique ; aucun orphelin |
| Vraie vérification de rôle coordinateur | C-P1-11 | `api/v1/permissions.py` | Non-membre 403 ; membre non-coordinateur 403 ; coordinateur 200 |
| Instruction réservée aux rôles habilités | C-P1-12 | `ctc_instruction_create` | 403 hors direction ; test |
| `set_step` exige capacité homologation/publication | C-P1-13 | `api/v1/validation` | Saut d'étape interdit ; test |
| Champs PII / lecture élargie (LegisticReview, code_lookup) | C-P2-02/03 | API ST/validation | Accès restreint au périmètre ; tests |

**Jalon J1** : 4 P0 clos, `check --deploy` propre, décisions signées.

---

## 5. Lot 2 — Consolider le cœur ST v3 (réception → GED → introduction)

**But** : rendre la chaîne la plus mature totalement fiable et testée de bout en bout.

| Tâche | Réf. | Critère d'acceptation |
|---|---|---|
| Unifier la validation d'introduction (toujours créer les examens) | C-P1-02 | Un seul service ; test : dossier validé via TD a ses revues |
| Renforcer l'indexation (VOTE/PROJECT + vote > 75 % revérifiés) | C-P2-08 | Indexation refusée si pièce/taux manquant |
| Corriger version métadonnée + faux positif conformité | C-P2-10/11 | `v{n}` correct dès v1 ; pas d'alerte sur versions successives |
| Métadonnées liées aux FK + motif d'écart | C-P2-09 | Divergence impossible ou tracée |
| Bordereau, annexes typées, PV_SC, registre de vote exposé | C-P2-07, A18 | Types de pièces dédiés ; vote affiché en GED |
| Notification poste 11 à la réception | C-P2-06 | Notification émise + test |
| Corriger contournements GED (legacy, code_lookup, téléchargement) | C-P2-01/02/14 | Tests de non-contournement verts |
| Corriger le test PV en échec | C-D1 | `test_pv_versions...` vert |
| Scénario 3 versions + vote + PV de bout en bout | Audit 17 | Test d'intégration GED complet |

**Jalon J2** : réception + GED + introduction testées de bout en bout, sans trou de permission.

---

## 6. Lot 3 — Compléter le parcours normatif (étapes 2 à 5)

| Tâche | Réf. | Critère d'acceptation |
|---|---|---|
| **SIG** : décider, puis soit retirer `GEOSPATIAL`, soit livrer modèle de couches + endpoint de clôture + permissions | C-P1-04/05, A7/A8 | Dossier `requires_sig` progresse ; 403 hors rôle ; test |
| **Examens** : monter un écran de décision par examen (ISO, env., éco., méthodo, juridique) | C-P0-03, C-P2-15/16/17 | Chaque examen a un formulaire accessible ; motif de refus obligatoire ; garde d'étape |
| **Attribution des revues en ST v3** (titulaires, ACGT/SG) | C-P1-06/16, A9 | Revue toujours attribuable ; pas de 403 incohérent ; test |
| **Juridique** : unifier/raccorder `STLegal*` ↔ `LegisticReview` → `check_all_reviews` | C-P1-07, A10 | La sortie CTC dépend d'une source d'avis unique |
| **FEC** : écran + affichage avis/réserves + transmission des conclusions | C-P2-25 | Avis visible coordonnateur/Pilotage ; écran monté |
| **Transmission** : prérequis (consolidation/validation/FEC APPROVED) + recalcul états | C-P1-03 | Transmission refusée sur état périmé ; tests |
| **Décision finale** : raccorder le circuit pôle 1 ou retirer l'action | C-P1-01, A2 | Décision possible ou retirée de l'UI |
| **Arbitrage retards** : service motivé + tracé, ou renommage | C-P1-09, A4 | Action réelle + AuditLog ; test |
| **Suppléance adjoint** : délégation datée reliée aux droits | C-P1-10, A5 | Acte tracé « pour le principal » ; test |

**Jalon J3** : parcours T0→T7 exécutable de bout en bout sur au moins un chemin documenté.

---

## 7. Lot 4 — Rôles backend sans interface

| Rôle | Tâche | Réf. | Critère |
|---|---|---|---|
| 09 Économie | Écran matrice/hypothèses/pièces + calcul cycle de vie | C-P2-19 | Décision possible depuis l'UI ; calcul vérifiable |
| 11 GAF | Financier réel (`finance-summary`), formulaire FINANCE, justificatifs, grand livre pôle | C-P2-20/21/22 | Plus de montants fictifs ; saisie fonctionnelle |
| 14 Communication | Module rédaction→relecture→publication + capacités | C-P2-23, A22 | Publication tracée ; permissions dédiées |
| 12 Enquête | Vue modération + portail public + fenêtre vérifiée | C-P2-24 | Soumission bornée ; modération habilitée |
| 08 Planification | Plan/livrables/examens + chronogramme daté + dépendances | C-P2-35 | Écrans réels (plus de placeholder) |
| 18/19 IT | Restauration + runbook + incidents + monitoring | C-P1-14/15 | Restauration testée ; registre opérationnel |

---

## 8. Lot 5 — Traçabilité, référentiels, conformité

| Tâche | Réf. | Critère |
|---|---|---|
| Unifier les `scope` d'audit et rendre l'audit croisé A.9 réel | C-P2-26 | Le filtre traçabilité remonte les actes réels ; test sur données réelles |
| Journaliser mandat/poste dans AuditLog ST | C-P2-29 | Chaque acte porte le poste/mandat |
| Journaliser les votes | C-P2-28 | Historique des votes conservé |
| Exposer les avis juridiques dans la traçabilité | C-P2-27 | Visible par les rôles habilités |
| Catalogue SC canonique (supprimer `SC-ETR`) | C-P2-30, A15 | Une seule source ; mapping tome complet |
| Découpler identifiants ST v3 / sous-rôles CTC | C-P2-31/32, A14 | Aucune collision inter-pôles ; test de non-confusion |
| Rapports `S-*` amorcés et testés | E6 | Permission + accès vérifiés |

---

## 9. Lot 6 — UI/UX et design system

| Tâche | Réf. | Critère |
|---|---|---|
| Brancher ou retirer les composants orphelins | UI P1.1 | Zéro composant mort |
| Remplacer/marquer les 12 placeholders | A22 | Statut explicite par module |
| Marquer le financier « démonstration » ou le brancher | C-P2-20 | Aucune donnée fictive non signalée |
| Retirer le raccourci Drive mort ST v3 | UI P2.1 | Plus de bouton en échec |
| Confirmations de transition + libellés + filtres actifs | UI P2.2/P2.3/P2.6 | Parcours sans ambiguïté |
| Aligner la palette officielle `#0095c9/#fff24b/#db3832` | UI §3 | Tokens conformes |
| Mobile/a11y/tables | UI P3.1-3.3 | Revue responsive + `aria-expanded` |

---

## 10. Lot 7 — Qualité, tests, documentation, exploitation

- Tests d'intégration **T0→T7** (LEGACY + ST v3) ; tests examens/SIG/enquête/`S-*` ; `check_all_reviews`, `mark_sig_completed`.
- Réintégrer `test_appstore`, `test_reporting`, `test_phoenix*` dans la suite CI ; `check --deploy` en CI.
- Test de **restauration réelle** sur environnement isolé + runbook RTO/RPO.
- Rotation des logs, rétention/planification des sauvegardes, monitor DB/uptime.
- Réécrire `docs/NAVIGATION_CTC_WEB.md` (widgets montés, réunions, 19/20/24, régression SIG/FEC) ; supprimer les templates orphelins.

---

## 11. Séquencement et dépendances

```
Lot 0 (décisions + .env + P0 PII)      [bloque tout]
        │
        ▼
Lot 1 (P0 restants + permissions)       [bloque l'exposition]
        │
        ├───────────────► Lot 2 (cœur ST v3)  ──┐
        │                                        │
        ├───────────────► Lot 3 (parcours)  ─────┼──► Jalon « parcours testé »
        │                                        │
        ├───────────────► Lot 4 (rôles UI)  ─────┘
        │
        ├───────────────► Lot 5 (traçabilité/référentiels)
        │
        ├───────────────► Lot 6 (UI/UX)
        │
        └───────────────► Lot 7 (qualité/exploitation) — continu
```

- Lots 2, 3, 4 parallélisables après Lot 1, sous réserve du circuit cible (Lot 0).
- Lot 5 dépend du référentiel canonique (Lot 0).
- Lot 7 démarre dès Lot 1 et se poursuit (tests au fil de l'eau).

## 12. Jalons et définition de « terminé »

| Jalon | Condition | Preuve |
|---|---|---|
| J0 — Cadré | Décisions Lot 0 signées ; `.env` prod conforme | Note signée + `check --deploy` |
| J1 — Sécurisé | 4 P0 clos | Tests de sécurité verts |
| J2 — Cœur fiable | Réception/GED/introduction testés T0b→T2b | Test d'intégration + captures |
| J3 — Parcours complet | T0→T7 exécutable sur 1 chemin | Test d'intégration + captures |
| J4 — Rôles couverts | 19 rôles avec scénario automatisé | Suite transverse verte |
| J5 — Traçable | Audit croisé réel + référentiels canoniques | Tests traçabilité/conformité |
| J6 — Prêt | 0 P1 ouvert, doc alignée, restauration testée | Revue finale |

**DoD par tâche** : code + test automatisé + capture/écran + trace d'audit + doc mise à jour + revue de sécurité permissions.

## 13. Risques de complétion

| Risque | Impact | Mitigation |
|---|---|---|
| Arbitrages Lot 0 tardifs | Blocage de 3-4 lots | Atelier de décision dédié en premier |
| Poursuite de deux circuits LEGACY/Phoenix | Dette et incohérences | Figer le périmètre cible avant Lot 2 |
| Restauration/prod non testée | Continuité non garantie | Environnement de recette isolé + test de reprise |
| Réutilisation des identifiants ST v3/CTC | Droits croisés silencieux | Découplage + test de non-confusion |
| Sécurité `.env` non traitée | Exposition en prod | Contrôle bloquant au jalon J0 |

## 14. Tableau de suivi (à remplir par l'équipe)

| Lot | Tâches | Faites | Restantes | Jalon |
|---|---|---|---|---|
| 0 — Décisions/sécu | 8 | 0 | 8 | J0 |
| 1 — P0/perm. | 7 | 0 | 7 | J1 |
| 2 — Cœur ST v3 | 9 | 0 | 9 | J2 |
| 3 — Parcours | 9 | 0 | 9 | J3 |
| 4 — Rôles UI | 6 | 0 | 6 | J4 |
| 5 — Traçabilité | 7 | 0 | 7 | J5 |
| 6 — UI/UX | 7 | 0 | 7 | — |
| 7 — Qualité | 5 | lot continu | — | J6 |
