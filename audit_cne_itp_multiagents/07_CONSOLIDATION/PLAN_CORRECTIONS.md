# PLAN DE CORRECTIONS (priorisé)

Aucune correction n'a été appliquée (mission d'audit). Plan proposé pour la deuxième équipe (développeurs), sous réserve d'arbitrage de la direction (voir `POINTS_A_ARBITRER.md`).

## Étape 1 — Urgentes (P0, avant toute mise en service)
1. **C-P0-01** Amendements publics : restreindre `list`/`retrieve`/`pending_review`, filtrer les champs PII, remplacer `reviewed_by` texte par FK `User`/CTC horodaté.
2. **C-P0-02** Transmission Pilotage : rendre `CTCTransmitPilotageView` `@transaction.atomic`, aligner la transition de statut macro (ou ne pas appeler `transition_to`), envoyer les notifications après commit.
3. **C-P0-04** Monter un bouton de transmission accessible (hub ou `space_home`).
4. **C-P0-03** Décider et appliquer : soit remonter les widgets d'examen/FEC (ISO, éco-env, économie, méthodologie, légistique, FEC) dans le shell, soit créer une vue « examen » unique et retirer les orphelins.

## Étape 2 — Importantes (P1)
5. **C-P1-01** Raccorder le circuit de commentaire du pôle 1 (ou acter que la décision finale est hors circuit et retirer le bouton).
6. **C-P1-02** Unifier la validation d'introduction sur un seul service qui initialise toujours les examens.
7. **C-P1-03** Durcir la transmission : `consolidation_completed_at`, `validated_at`, `IndustrialConsultation.status=='APPROVED'`, interdire si `returned_to_sc_at` ; recalculer `all_reviews_completed`/`industrial_completed_at` à chaque décision.
8. **C-P1-04/C-P1-05** Trancher le SIG : retirer `GEOSPATIAL`/`requires_sig` de l'UI/doc, ou créer endpoint de clôture + modèle de couches + permissions serveur.
9. **C-P1-06/C-P1-07** Trancher LEGACY/v3 : affectation des revues en v3, raccordement de l'avis juridique v3 à `check_all_reviews`.
10. **C-P1-08** Approbation des demandes : implémenter le droit temporaire réel **ou** reformuler l'intitulé et la notification.
11. **C-P1-09** Arbitrage des retards : implémenter relance/réallocation motivée et auditée, ou renommer l'écran « Retards signalés » et retirer `can_arbitrate_delays`.
12. **C-P1-10** Suppléance de l'adjoint : brancher les délégations Phoenix sur les droits CTC, avec dates et journal.
13. **C-P1-11..13** Permissions : vraie vérification `IsCTCCoordinator`, instruction réservée aux rôles habilités, `set_step` exigeant `HOMOLOGATION`/`PUBLICATION`.
14. **C-P1-14/15** Restauration : `manage.py restore_phoenix` + test de reprise isolé + runbook RTO/RPO ; corriger `update_prod.sh` (`sqlite3 .backup`, arrêt si sauvegarde échouée, gitignore `backups/`).
15. **C-P1-16** Affectation ISO : cibler ACGT ou autoriser `veille_sg` selon l'arbitrage.
16. **C-P1-17** Sécurité prod : `.env.production` de référence, `ALLOWED_HOSTS` nominatif, HTTPS forcé, Docker ne pas charger le `.env` de dev.

## Étape 3 — Améliorations fonctionnelles (P2)
17. GED : bordereau, annexes typées, PV_SC, registre de vote exposé, contrôle vote à l'indexation, correction version/conformité, métadonnées liées aux FK, test des 3 versions.
18. Économie : écran matrice/hypothèses/pièces, calcul cycle de vie, exposer valeurs vérifiables.
19. GAF : remplacer le financier statique par `finance-summary`, formulaire de saisie FINANCE, justificatifs, vue grand livre du pôle.
20. Communication : module `communication` réel (brouillon→relecture→publication), capacités `st_can_publish`/`st_can_broadcast`, notification à la publication.
21. Enquête : vraie vue de modération + portail public + fenêtre d'enquête vérifiée.
22. Traçabilité : unifier les `scope` (`st/st_pole/system` ou `ctc/ctm`), journaliser mandat/poste dans AuditLog ST, journaliser les votes, exposer les avis juridiques.
23. Référentiels : catalogue SC canonique unique (supprimer `SC-ETR` fantôme), découpler les identifiants ST v3 des sous-rôles CTC historiques.
24. Planification : écrans plan/livrables/examens, modèle de chronogramme daté, exploiter `blocked_by`.

## Étape 4 — Ergonomie (P3) et vérifications complémentaires
25. UI : marquer le financier « démonstration », retirer le raccourci Drive mort pour ST v3, confirmations de transition, libellés, filtres actifs.
26. Design system : aligner tokens et composants sur `#0095c9/#fff24b/#db3832` ; corriger typographie mobile et tableaux.
27. Documentation : corriger `NAVIGATION_CTC_WEB.md` (widgets montés, réunions, numérotation 19/20/24, régression SIG/FEC/examens) ; retirer les templates orphelins ou les monter.
28. Tests à ajouter : chaîne T0→T7 (LEGACY et ST v3), examens ISO/éco/scientifique/FEC, SIG, enquête, rapports `S-*`, `check_all_reviews`, `mark_sig_completed`, restauration réelle ; corriger `test_pv_versions_freeze...` (C-D1) et réactiver `test_appstore`/`test_phoenix*` dans la suite ciblée.
29. Exploitation : rotation des logs, rétention/planification des sauvegardes, monitoring DB/uptime, `check --deploy` en CI.
