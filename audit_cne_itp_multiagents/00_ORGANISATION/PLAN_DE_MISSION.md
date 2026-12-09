# PLAN DE MISSION — Audit multiagents CNE-ITP

Date de lancement : 23/11/2026. Directeur de mission : assistant (opencode, mode deepseek-flash).
Nature : audit fonctionnel, technique, institutionnel et ergonomique. **Aucune modification du code de production.**

## 1. Objet

Répondre, avec preuves, à la question : « La plateforme CNE-ITP permet-elle réellement aux membres de la Coordination du Secrétariat technique (CTC) d'exercer leurs fonctions de manière efficace, sécurisée et conforme aux responsabilités qui leur sont confiées ? »

## 2. Organisation

Le directeur coordonne **19 auditeurs spécialisés** correspondant aux 19 sous-rôles logiciels CTC, répartis en 4 pôles, plus **6 missions transversales**. Les sous-agents `explore` (lecture seule) sont lancés par vagues parallèles ; le directeur rédige et consolide les rapports afin d'éviter les conflits d'écriture.

### Vagues

| Vague | Agents | Dossier |
|---|---|---|
| A | 01 Coordonnateur principal, 02 Adjoint, 03 Assistant exécutif, 04 Veille ACGT, 05 Veille SG | 01_DIRECTION_OPERATIONS, 02_ANALYSE_DOCUMENTAIRE |
| B | 06 Juridique, 07 Environnement, 08 Planification, 09 Économie, 10 Scientifique | 02_ANALYSE_DOCUMENTAIRE |
| C | 11 GAF, 12 Enquêtes, 13 FEC, 14 Communication | 03_LOGISTIQUE_COMMUNICATION |
| D | 15 SIG BEAU, 16 SIG OVD, 17 Indexation, 18 IT BTC, 19 IT SG-ITP | 04_APPUI_TECHNIQUE |

### Transversaux (Phase 2)

A. PARCOURS_METIERS · B. PERMISSIONS · C. UI_UX · D. QUALITE_TECHNIQUE · E. TRACABILITE_REPORTING · F. CONFORMITE_INSTITUTIONNELLE.

## 3. Méthode

Chaque auditeur enquête selon six dimensions : fonctionnalités, interface, logique métier, technique, sécurité/permissions, ergonomie professionnelle. Un dossier de test type (proposition, 3 versions, contributions, vote de SC, PV_SC, annexes, bordereau) est recherché ; à défaut un scénario théorique est décrit et signalé comme non testé.

### Niveaux de preuve imposés
CODE · VISIBLE · TESTÉ · NON TESTÉ · INDISPONIBLE · À ARBITRER.

### Gravité (consolidation)
P0 critique · P1 majeur · P2 modéré · P3 mineur, avec confiance élevée/moyenne/faible.

## 4. Garde-fous

- Lecture seule sur le code de production ; aucune migration, aucun changement de schéma.
- Tests uniquement via `config.settings_test` (base isolée) ou instance de capture dédiée.
- UI live sur instance isolée, comptes fictifs, notifications neutralisées ; jamais sur données officielles.
- Preuves sanitizées (aucun mot de passe, jeton, secret, donnée personnelle non nécessaire).
- Une interdiction métier légitime n'est pas un bug.

## 5. Livrables

Arborescence `audit_cne_itp_multiagents/` : 19 rapports individuels, 6 transversaux, consolidation (anomalies, matrice fonctionnelle, plan de corrections, points à arbitrer), preuves, et `RAPPORT_GENERAL_AUDIT_CNE_ITP.md`.
