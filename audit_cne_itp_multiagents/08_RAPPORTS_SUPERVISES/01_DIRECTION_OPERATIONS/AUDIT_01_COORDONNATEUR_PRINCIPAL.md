# AUDIT 01 — Coordonnateur principal (`coordonnateur_principal`)

Audit en lecture seule. Aucun test exécuté par l'agent ; niveaux CODE / VISIBLE / NON TESTÉ. Le test global pytest est traité en Phase 3.

## 1. Identification
- Agent 01, poste ST-V3-01 (`apps/governance/st_matrix.py:17`), sous-rôle `coordonnateur_principal` (`web/ctc_views.py:52`), espace `ST` (Coordination, `st_spaces.py:11-18`).
- Capacités : `can_route_documents`, `can_arbitrate_delays`, `can_transmit_directoire` (`ctc_views.py:308-312`).
- Modules : `web/ctc_views.py`, `templates/ctc/app/components/{space_home,dossiers_view,delays_view,instruction_module}.html`, composants legacy `templates/ctc/composants/{console_arbitrage_retards,hub_routage_documentaire,hero_header}.html`, `st_spaces.py`, `st_permissions.py`, `st_reports.py`, `st_operations.py`, `web/urls.py`.

## 2. Mission professionnelle
Superviser les dossiers normatifs, valider l'introduction, suivre les étapes, arbitrer les retards, transmettre au Pilotage, émettre des instructions.

## 3. Fonctionnalités constatées
| Fonction | Preuve | Niveau |
|---|---|---|
| Résolution sous-rôle par mandat Phoenix, repli CTC | `ctc_views.py:132-146,254-269` | CODE |
| Contexte de privilèges (routage, arbitrage, transmission) | `ctc_views.py:295-357,487-488` | CODE |
| File de coordination (RECEPTION→SIGNED_OUT) | `ctc_views.py:419-448,802-806` | CODE |
| Liste retards (≥14 j, non signés) | `ctc_views.py:807-810` | CODE |
| Validation introduction `/reception/` créant les examens | `ctc_views.py:1479-1492` + `_initialize_ctc_reviews:149-223` | CODE |
| Décision `/validation/` (valider/renvoyer) | `ctc_views.py:1545-1594` | CODE |
| Transmission Pilotage + notifications | `ctc_views.py:1339-1391` | CODE |
| Consolidation chef pôle 2, anti-auto-confirmation | `ctc_views.py:1512-1542` ; `st_operations.py:210-218` | CODE |
| Instructions (endpoint) | `ctc_views.py:1716-1762` | CODE |
| Tableau de bord coordination | `space_home.html:56-114` | VISIBLE |
| Journal d'audit middleware | `apps/core/ctc_audit.py:32-186` | CODE |

## 4. Fonctionnalités manquantes
| Besoin | Attendu | Actuel | Preuve | Conséquence |
|---|---|---|---|---|
| Arbitrage réel des retards | Réallocation/relance persistée et tracée | Liste seule ; « Décider » → `#dossiers` | `delays_view.html:22-23` ; aucun endpoint `web/urls.py:204-229` | Arbitrage déclaratif |
| Console d'arbitrage | Actions métier | Composant non monté, « Statut fictif », `showToast` | `console_arbitrage_retards.html:26,118-124` | Code mort |
| Hub de routage | Interface de routage | Non inclus dans le shell | `hub_routage_documentaire.html:1-73` ; grep app.html | Capacité sans surface |
| Bouton transmission Pilotage | Action UI | Aucun dans composants montés | `hub_routage_documentaire.html:53` (orphelin) | POST direct seulement |
| Décision finale opérationnelle | Enregistrer `validated_at` | 409 « circuit de commentaire du chef du pôle 1 » | `ctc_views.py:1576-1580` | Jalon final impossible |
| Reprise après renvoi | Endpoint de reprise | Aucune ; 409 | `ctc_views.py:1565-1566,1582-1590` | Dossier bloqué |
| Instructions accessibles ST-V3-01 | Entrée menu + module | `instructions` absent de `st_allowed_views` | `st_spaces.py:200-216` ; `app.html:263-264` | Module inaccessible (403) |
| Consolidation avant transmission | Refus si absente | Non vérifié | `ctc_views.py:1363-1368` | Transmission sans consolidation |

## 5. Problèmes d'interface
- Deux boutons « Valider » aux effets différents : `space_home.html:76` (`/validation/`) vs `dossiers_view.html:193` (`/reception/`, seul à créer les examens).
- « Décider » des retards mène à `#dossiers` sans action (`delays_view.html:23`).
- Demandes CTC affichées vides : `{{ d.motif|default:d.resource }}` (`space_home.html:109`) vs champs `restricted_resource`/`reason` (`models.py:488-494`).
- Message statique « Décision finale en attente… » (`space_home.html:78`).
- Composants orphelins laissant croire à des fonctions actives.
- Test de sous-chaîne `ctc_sub_role in 'coordonnateur_principal,coordonnateur_adjoint'` (`dossiers_view.html:187`).

## 6. Bugs et incohérences
| # | Module | Comportement | Reproduction | Preuve | Gravité | Confiance |
|---|---|---|---|---|---|---|
| B1 | Introduction | `/validation/ action=validate` sur RECEPTION appelle `mark_intake_validated` sans `_initialize_ctc_reviews` → MULTI_REVIEW sans examens | Cliquer « Valider l'entrée » tableau de bord | `ctc_views.py:1573-1574` vs `:1490-1491` ; `models.py:857-865,874-892` | P1 | Élevée |
| B2 | Transmission | Autorisée sans consolidation ni `validated_at` | POST `transmettre-pilotage` | `ctc_views.py:1363-1370` | P1 | Élevée |
| B3 | Décision finale | 409 systématique hors introduction ; `validated_at` jamais posé | POST validation finale | `ctc_views.py:1576-1580,1585` | P1 | Élevée |
| B4 | Instructions | Module 403 pour ST-V3-01 | GET `/ctc/espace/instructions/` | `st_spaces.py:200-216` ; `app.html:263` ; `ctc_views.py:949-953` | P2 | Élevée |
| B5 | Instructions | Tout membre CTC peut créer une instruction globale | POST `/ctc/instructions/creer/` | `ctc_views.py:1722-1723` | P2 | Élevée |
| B6 | Revues ISO | Assigné au 1er ISO_EXPERT, décision exige `veille_acgt` → 403 si SG | — | `ctc_views.py:1250-1253,1271,168-181` | P2 | Élevée |
| B7 | Renvoi | Aucune reprise après renvoi | Renvoyer puis revalider | `ctc_views.py:1565-1566,1582-1590` | P2 | Élevée |
| B8 | Retards | Pas d'action d'arbitrage | Cliquer « Décider » | `delays_view.html:22-23` | P2 | VISIBLE |
| B9 | Demandes CTC | Ligne sans texte | Ouvrir section Demandes | `space_home.html:109` vs `models.py:488-494` | P3 | Élevée |
| B10 | Console arbitrage | Statuts/actions fictifs | — | `console_arbitrage_retards.html:26,118-124` | P3 | Élevée |
| B11 | QR traçabilité | QR pour toute norme, simple login | GET `/ctc/norme/<pk>/qr/` non-CTC | `ctc_views.py:1674-1691` | P3 | Moyenne |
| B12 | Dossiers | Test sous-chaîne en gabarit | Analyse template | `dossiers_view.html:187` | P3 | Élevée |

## 7. Permissions
- Accès modules via `st_allowed_views` (403 sinon) `ctc_views.py:949-953`. `instructions` non listé (`st_spaces.py:200-216`).
- Sous-rôle revérifié côté serveur à chaque POST (`ctc_views.py:1480,1556,1354,1313`) ; gel plateforme 423 (`:1302,1344,1410,1519,1552,1724`).
- CSRF actif, `X-CSRFToken` envoyé par les composants.
- Séparation : consolidation (chef P2) ≠ validation (coordonnateur) ; mais transmission ne vérifie ni `validated_at` ni émetteur ≠ validateur (B2).
- Suroctroi : instruction à tout membre CTC (B5) ; QR à tout authentifié (B11).

## 8. Expérience utilisateur
Tableau de bord lisible, navigation courte cohérente avec la matrice, traçabilité correcte. Frictions : deux boutons d'entrée divergents, arbitrage sans action, décision finale annoncée indisponible, instruction inaccessible, demandes vides, pas de bouton de transmission monté.

## 9. Recommandations
1. Unifier l'entrée d'introduction sur `validate_intake` (ou aligner `/validation/`).
2. Exiger `consolidation_completed_at` (et selon règle `validated_at`) avant transmission.
3. Trancher le jalon final (raccorder le circuit pôle 1 ou documenter l'exception).
4. Rendre l'arbitrage réel (service + audit) ou renommer l'écran.
5. Monter le hub de routage / bouton transmission, ou retirer les composants orphelins.
6. Rendre `instructions` accessible au coordonnateur et restreindre la création.
7. Corriger libellés demandes et test de sous-chaîne.
8. Aligner le contrôle ISO sur `veille_acgt` + `veille_sg`.
9. Prévoir une reprise après renvoi ou le déclarer terminal.
10. Ajouter des tests `/validation/`, `/transmettre-pilotage/`, accès `instructions` v3.

## 10. Verdict individuel
**Partiellement fonctionnel.** Le socle de supervision (contexte, lecture, files, réception, consolidation, renvoi, transmission, audit) existe, mais l'introduction via tableau de bord ne crée pas les examens (P1), la décision finale est bloquée (P1), la transmission ne contrôle pas la consolidation (P1), et l'arbitrage/instructions/transmission manquent de surfaces réelles. Limites : audit statique, aucun test exécuté.
