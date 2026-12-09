# RAPPORT GÉNÉRAL D'AUDIT — PLATEFORME CNE-ITP

Mission : audit multiagents (19 sous-rôles CTC + 6 missions transversales), réalisé le 23/11/2026. Audit en lecture seule sur le code de production ; tests et captures sur instance isolée. Directeur de mission : assistant (mode audit). Aucune correction appliquée.

Question centrale : **la plateforme CNE-ITP permet-elle réellement aux membres de la Coordination du Secrétariat technique d'exercer leurs fonctions de manière efficace, sécurisée et conforme ?**

---

## A. Synthèse exécutive

La plateforme possède un **noyau réel et solide** : la réception administrative (poste 6) et la chaîne GED/indexation (postes 10/11) sont outillées, contrôlées côté serveur, tracées et partiellement testées. La matrice ST v3, les mandats, la séparation indexation/introduction et la confirmation à double regard sont des acquis sérieux.

En revanche, **le parcours normatif complet n'est pas opérationnel** en l'état :
- l'étape SIG est un **cul-de-sac** (dossier bloqué dès que `requires_sig=True`) ;
- les **examens spécialisés** (ISO, juridique, environnemental, planification, économie, scientifique) et la **consultation FEC** reposent sur des **widgets orphelins** : aucune interface de décision n'est montée ;
- la **transmission au Pilotage** cumule une transition de statut incompatible et l'absence d'atomicité, et **aucun bouton de transmission** n'est accessible ;
- la **décision finale** est bloquée volontairement (409) ;
- plusieurs rôles n'existent que côté backend sans interface (économiste, communication, enquête, GAF).

Côté sécurité, un **défaut critique P0** expose des données personnelles via l'API des amendements publics, et plusieurs permissions legacy sont plus larges que la matrice déclarée (`IsCTCCoordinator` ≡ membre CTC, instruction globale, `set_step` sautant l'homologation).

**Verdict général : Partiellement exploitable.** Le périmètre « réception + indexation/introduction » est exploitable avec réserves ; le reste du circuit et la majorité des rôles spécialisés ne le sont pas.

---

## B. Couverture réelle de l'audit

- **Rôles étudiés** : 19/19 (lecture du code + rapports individuels).
- **Rôles rendus en interface** : 19/19 en captures desktop/mobile (**VISIBLE**), sur base anonymisée.
- **Rôles validés par un parcours de bout en bout TESTÉ** : **0**. Aucune chaîne T0→T7 n'a été exécutée de bout en bout.
- **Parcours exécutés** : suite ciblée rejouée = **129 passed / 1 failed** ; sondes de comportement = **10 passed** + **5 passed** ; migrations `--check` = OK.
- **Parcours non testables / non exécutés** : circuit LEGACY complet, examens spécialisés, SIG, enquête publique, transmission à l'état réel, restauration d'exploitation.
- **Modules examinés** : `web/ctc_views.py`, `apps/governance/*` (st_*, phoenix_*), `apps/validation`, `apps/norms`, `api/v1/*`, `api/v1/mobile`, `templates/ctc/*`, `templates/static/js/*`, `deploy/`, `config/settings.py`, documentation de référence.
- **Limites d'environnement** : audit statique majoritaire ; captures VISIBLE mais pas de test navigateur de bout en bout validé ; services externes (mail/FCM/Twilio/DeepSeek) désactivés ; fidélité de style dépendante du CDN.

---

## C. Bilan par pôle

- **Pôle 1 — Direction des Opérations** : supervision et files présentes ; mais décision finale bloquée (409), transmission non fiable/sans bouton, arbitrage des retards inexistant, instructions inaccessibles au coordonnateur v3, second chemin d'entrée ne créant pas les examens. *Partiellement fonctionnel.*
- **Pôle 2 — Analyse et Ingénierie Documentaire** : avis juridiques ST v3 réels et testés mais non raccordés à la sortie CTC et sans toilettage structuré ; examens ISO, environnemental, économie, planification, scientifique **sans interface montée** ; revues non attribuables en ST v3. *Partiellement fonctionnel / bloqué selon rôle.*
- **Pôle 3 — Logistique, Communication, Relations extérieures** : GAF limité à une maquette statique malgré un backend comptable réel ; communication en placeholders ; enquête publique non outillée et vulnérable (P0) ; FEC sans écran et transmission contournable. *Non fonctionnel à partiellement fonctionnel.*
- **Pôle 4 — Bureau d'Appui Technique et Numérique** : GED/indexation solide avec réserves ; SIG absent et bloquant ; exploitation IT partielle (sauvegarde réelle, restauration non qualifiée, incidents non outillés, console fictive). *Partiel.*

Détail : `07_CONSOLIDATION/MATRICE_FONCTIONNELLE.md`.

---

## D. Matrice des fonctionnalités

Voir `07_CONSOLIDATION/MATRICE_FONCTIONNELLE.md` (19 postes × fonction attendue / disponible / testée / problème / priorité). Résumé : 2 rôles réellement opérationnels avec réserves (03 réception, 17 GED), 1 partiel (06 avis ST), 7 backend-sans-interface, 9 bloqués par absence d'UI ou de workflow.

---

## E. Liste consolidée des anomalies

Voir `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`. Décompte :
- **P0 : 4** — PII amendements publics ; transmission Pilotage (transition + atomicité) ; étapes 3/4 sans interface ; transmission sans bouton.
- **P1 : 17** — décision finale, double chemin d'introduction, transmission sans prérequis/états périmés, SIG dead-end/absent, revues non attribuables, juridique v3 non raccordé, approbation sans effet, arbitrage absent, suppléance absente, permissions legacy trop larges, instruction globale, `set_step`, restauration, déploiement, affectation ISO, sécurité prod.
- **P2 : 35** — dont GED (bordereau/annexes/PV/vote, version, conformité), économie (matrice/calcul/pièces), GAF (UI fictive), communication, enquête, traçabilité (scopes), référentiels SC, double identité des sous-rôles.
- **P3** : finition UI, doc obsolète, composants orphelins, logs non rotatifs.

Chaque anomalie consolidée porte un identifiant `C-Px-nn`, une preuve `fichier:ligne`, une reproduction et une recommandation.

---

## F. Fonctions manquantes (inventaire séparé)

Ne pas confondre avec les bugs ci-dessus.
- **SIG** : moteur, modèle de couches, dépôt, consultation, action de clôture.
- **Examens** : formulaires de décision montés (ISO, environnement, économie, méthodologie, juridique), références/pièces/versionnement.
- **GED** : bordereau, annexes typées, PV_SC, registre de vote détaillé, bordereau d'indexation.
- **Économie** : matrice économique, hypothèses, calcul de cycle de vie, pièces justificatives.
- **GAF** : saisie d'écritures dans l'UI, grand livre consolidé, justificatifs, états.
- **Communication** : module de rédaction/relecture/publication, relations usagers, capacités dédiées.
- **Enquête publique** : portail de soumission, modération, réponses, décisions par contribution, preuve de consultation.
- **Planification** : plan de travail, livrables, chronogramme daté, replanification, dépendances.
- **Exploitation** : restauration, runbook RTO/RPO, registre d'incidents, monitoring, rétention des sauvegardes.
- **Suppléance** : délégation de coordination de l'adjoint.

---

## G. Problèmes d'interface

Voir `05_AUDITS_TRANSVERSAUX/UI_UX.md`. Principaux : 15 composants métier orphelins ; 12 modules « Module à venir » (dont tout le Pôle 4) ; financier à valeurs codées en dur sans label et boutons inertes ; raccourci Drive mort pour ST v3 ; transitions sans confirmation ; dérive de palette (`#2563eb`, violets) vs `#0095c9/#fff24b/#db3832` ; typographie mobile forcée et tableaux sans défilement ; documentation de navigation obsolète.

---

## H. Problèmes d'organisation et de procédure

- Coexistence non tranchée **LEGACY / ST v3 / Phoenix** : identifiants de sous-rôles réutilisés, collisions `expert_juridique`/`gaf`/etc., revues v3 non raccordées à la sortie CTC.
- **Trois régimes de permissions** (adhésion legacy, drapeau `is_ctc_staff`, mandat ST v3) dont le plus permissif (`is_ctc_staff`) suffit à des actes sensibles.
- **Double identité institutionnelle** : les 19 sous-rôles CTC, les 19 postes ST v3 et les 24 postes Phoenix ne sont pas hermétiques, contrairement au `REFERENTIEL_PHOENIX`.
- **Référentiel SC non canonique** (7 vs 8 codes, `SC-ETR` fantôme, libellés divergents).
- **Traçabilité fragmentée** : deux journaux, scopes incohérents rendant l'audit croisé A.9 vide sur données réelles, votes et avis juridiques hors journal principal.
- **Continuité de service** non démontrée : restauration non opérationnelle, incidents non outillés.

---

## I. Travaux prioritaires

Voir `07_CONSOLIDATION/PLAN_CORRECTIONS.md`. En synthèse :
1. **Urgent (P0)** : sécuriser l'API des amendements publics ; fiabiliser/atomiser la transmission Pilotage ; monter les interfaces d'examen et de transmission.
2. **Important (P1)** : décision finale, chemin d'introduction unique, prérequis de transmission, sort du SIG, raccordement LEGACY/v3, approbation/droit réel, arbitrage, suppléance, permissions (`IsCTCCoordinator`, instruction, `set_step`), restauration/déploiement, sécurité prod.
3. **Améliorations (P2)** : GED documentaire complet, économie, GAF, communication, enquête, traçabilité, référentiels.
4. **Ergonomie (P3)** : design system, mobile/accessibilité, documentation, nettoyage des orphelins.
5. **Vérifications complémentaires** : test d'intégration T0→T7 (LEGACY et v3), tests examens/SIG/enquête/rapports `S-*`, test de restauration réelle, `check --deploy` en CI.

---

## J. Verdict général

**Verdict : PARTIELLEMENT EXPLOITABLE.**

- **Exploitable avec réserves** : réception administrative (poste 6), indexation/confirmation GED (postes 10/11), avis juridiques ST v3 en tant que registre consultatif.
- **Non exploitable en l'état** : circuit complet de la norme (étapes 2 à 5), transmission au Pilotage, décision finale, examens spécialisés en interface, SIG, consultation FEC, communication, enquête publique, exploitation/continuité.
- **Sécurité** : un P0 de confidentialité (amendements publics) et plusieurs P1 de permissions doivent être traités avant toute exposition.

Aucune conclusion de « plateforme prête » n'est possible : les parcours critiques n'ont pas été vérifiés de bout en bout, et plusieurs d'entre eux sont structurellement inaccessibles depuis l'interface. Le noyau ST v3 réception/GED constitue une base saine à conserver et à étendre, après arbitrage des points institutionnels listés dans `07_CONSOLIDATION/POINTS_A_ARBITRER.md`.

---

### Annexes
- Rapports individuels : `01_DIRECTION_OPERATIONS/`, `02_ANALYSE_DOCUMENTAIRE/`, `03_LOGISTIQUE_COMMUNICATION/`, `04_APPUI_TECHNIQUE/`.
- Transversaux : `05_AUDITS_TRANSVERSAUX/`.
- Preuves : `06_PREUVES/` (captures, tests, logs sanitisés, migrations).
- Consolidation : `07_CONSOLIDATION/`.
- Organisation : `00_ORGANISATION/`.
