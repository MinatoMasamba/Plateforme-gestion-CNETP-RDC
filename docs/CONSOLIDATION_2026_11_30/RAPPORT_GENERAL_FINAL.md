# Rapport général — Consolidation CNE-ITP (passe du 30/11/2026)

> Statut : **rapport intermédiaire**. La mission complète (audits P0/P1/P2/P3 +
> 15 améliorations + recette E2E) n'est pas achevée. Voir les limites ci-dessous.

## A. État initial

- Audits exploités : 1 audit fonctionnel complet (28/11/2026) + 2 recueils de
  captures + audits internes du dépôt. Audit général du 23/11 **non fourni**.
- Documents institutionnels : 1 rapport de réorganisation adopté, référentiels
  Phoenix/ST V3 dans le dépôt ; many documents de l'atelier 30/11 **manquants**.
- Anomalies historiques recensées (audit 28/11) : 77 fonctionnalités — 39 présentes,
  29 partielles, 9 absentes ; 4 risques critiques.
- Tests initiaux exécutés : `check` OK ; 16 tests ciblés réussis (7 sous-tests).

## B. Corrections des audits (passe courante)

| Priorité | Recensées (28/11) | Corrigées cette passe | Restantes |
|---|---:|---:|---:|
| P0 (risques critiques) | 4 | 1 (sécurité documentaire) | 3 |
| P1 | non fourni | 0 | à établir |
| P2 | non fourni | 0 | à établir |
| P3 | non fourni | 0 | à établir |

## C. Fonctionnalités

| Indicateur | Avant (28/11) | Après |
|---|---:|---:|
| Fonctionnalités présentes | 39 | 39 (+ téléchargement admin tracé) |
| Fonctionnalités partielles | 29 | 29 |
| Fonctionnalités absentes | 9 | 9 |
| Backends sans interface | non mesuré | non mesuré |
| Interfaces sans backend | non mesuré | non mesuré |
| Modules bloqués | non mesuré | non mesuré |
| Parcours E2E validés | non exécuté | non exécuté |
| Rôles CTC opérationnels | non testé | non testé |

## D. Quinze améliorations

Aucune des 15 améliorations n'est achevée. Le point 08 (simulations A–D) est
**bloqué** faute de `Theme1.pdf` pages 24–27. Les points 13/15 (expert indépendant,
structures de provenance) ne sont pas commencés. Le présent lot a traité un
besoin transverse de sécurité documentaire et un centre de téléchargement.

## E. Résultats techniques (passe courante)

- Fichiers modifiés/créés : ~15 (voir `CHANGELOG.md`).
- Migrations créées : 1 (`documents.0004_documentdownloadevent`).
- Endpoints sécurisés : `/api/v1/documents/`, `/api/v1/documents-bridge/`,
  `/api/v1/collaborators/`, `/media/documents/...`, `documents/telecharger/<id>/`.
- Tests réussis : 16 (+7 sous-tests). Tests échoués : 0. Tests non exécutés : suite complète, E2E, Flutter.
- Commits produits : à créer dans cette passe.

## F. Verdict

**PARTIELLEMENT EXPLOITABLE** (inchangé sur le périmètre global).

Justification : le socle métier est réel, mais 3 risques critiques subsistent
(adhésion expert/CTM, chaîne vote/PV, stubs trompeurs) et aucun parcours E2E
n'a été validé. La sécurité documentaire a été significativement renforcée et
testée, mais la plateforme n'est pas prête pour la production.

## Limites de cette passe

- Environnement aarch64 : venv `mon_env` x86_64 inutilisable, contournement local.
- Serveur de production inaccessible.
- Suite de tests complète et tests Flutter non exécutés.
- Documents de l'atelier 30/11 et audit général 23/11 manquants.
