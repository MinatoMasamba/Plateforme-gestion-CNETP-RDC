# Matrice générale fonctionnelle (état réel)

Base : audit fonctionnel statique du 28/11/2026 (commit `ce889cd`, 77 fonctionnalités / 10 domaines).
Les statuts ci-dessous reprennent l'audit et sont complétés par la vérification du code courant.

## 1. Synthèse par domaine

| # | Domaine | Fonctionnalités | Présent | Partiel | Absent |
|---|---:|---:|---:|---:|---:|
| 1 | Portail et authentification | 5 | 4 | 0 | 1 |
| 2 | Enregistrement et habilitation des experts | 7 | 2 | 3 | 2 |
| 3 | Espace de travail de l'expert | 8 | 4 | 3 | 1 |
| 4 | Bibliothèque et gestion documentaire | 10 | 5 | 4 | 1 |
| 5 | Élaboration collaborative des normes | 10 | 3 | 7 | 0 |
| 6 | Votes et décisions | 6 | 2 | 3 | 1 |
| 7 | Réunions des Sous-Commissions | 7 | 5 | 2 | 0 |
| 8 | Grande plénière et Comité de pilotage | 8 | 4 | 4 | 0 |
| 9 | Secrétariat, coordination, administration | 8 | 8 | 0 | 0 |
| 10 | Travail en connectivité limitée | 6 | 3 | 2 | 1 |
| | **Total** | **77** | **39** | **29** | **9** |

## 2. Fonctionnalités ABSENTES (9)

| N° | Fonctionnalité | Domaine | Action |
|---|---|---|---|
| 1 | Choix expert indépendant / expert agréé | Portail | Créer (point 13) |
| 2 | Formulaire d'inscription de l'expert agréé | Habilitation | Créer |
| 3 | Demande d'accès documentaire auprès de la DRN | Habilitation | À arbitrer (DRN non définie dans le code) |
| 4 | Interface de traitement des demandes DRN | Habilitation | À arbitrer |
| 5 | Tableau de bord de l'expert indépendant | Espace expert | Créer (point 13) |
| 6 | BNCE — banque nationale de connaissances | Documentation | À arbitrer (périmètre non défini) |
| 7 | Proposition de travail normatif du Secrétariat | Élaboration | Créer |
| 8 | Traitement des observations et désaccords | Votes | Créer |
| 9 | Synchronisation hors connexion | Connectivité | Compléter (partiel → complet) |

Classification : **FONCTIONNALITÉ ABSENTE** pour 1,2,5,7,8,9 ; **EN ATTENTE D'ARBITRAGE INSTITUTIONNEL** pour 3,4 (DRN) et 6 (BNCE).

## 3. Fonctionnalités PARTIELLES prioritaires (extrait)

| Fonctionnalité | Constat audit | État code courant | Action |
|---|---|---|---|
| Formulaire expert indépendant | Formulaire générique | Partiel confirmé | Compléter (point 13) |
| Choix ministère + structure | Structures OK, pas de modèle ministère | Partiel | Compléter (point 15) |
| Tableau de bord expert agréé | SPA unique `/app/` | Partiel | Compléter (point 03) |
| Recherche/classement bibliothèque | Tome réel, domaine non filtré | Partiel | Compléter |
| Commentaires et observations | `NormeComment` non branché SPA expert | Partiel | Connecter (point 12) |
| Vote / PV | Vote réunion ne modifie pas le statut norme ; PDF PV mort | **P0 confirmé** | Corriger |
| Transmission au COPIL | Vue CTC présente | Vérifier atomicité/prérequis | Corriger/consolider |
| Scellement/sceau | Statut final + JO, pas de sceau | Partiel | À arbitrer |

## 4. Risques critiques (voir ANOMALIES_P0.md)

1. Sécurité documentaire (`documents-bridge` AllowAny, `/api/v1/documents/` expose tout, `/media/` sans contrôle) — **corrigé partiellement**.
2. Adhésion expert : CTM saisi non sauvegardé — à corriger.
3. Chaîne vote/PV : vote ne change pas le statut de la norme, PDF PV mort — à corriger.
4. Stubs trompeurs (`alert()` pièces jointes, téléchargement Drive) — à corriger.

## 5. Méthode de mise à jour

Chaque ligne devra recevoir : identifiant, source (rapport/page), backend, frontend,
API, Flutter, base de données, permissions, tests, priorité, critères d'acceptation,
état final. Cette matrice est le document directeur de la mission.
