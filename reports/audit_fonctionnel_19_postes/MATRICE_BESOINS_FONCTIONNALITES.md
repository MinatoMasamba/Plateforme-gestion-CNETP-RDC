# Matrice besoins et fonctionnalités

Date : 31 octobre 2026. Périmètre : code courant, copie SQLite isolée, comptes de capture ; aucun envoi réel.

**Aucun PASS métier global.** Une preuve API ou une capture seule reste PARTIELLE selon les dix critères demandés.

| Responsable | Besoin | Écran | Source / API | Données | Statut | Écart ou preuve |
|---|---|---|---|---|---|---|
| 1–5 | Entrée après réception, rapport et indexation | dossiers | web/ctc_views.py::CTCReceptionActionView | CTCProcessus | PARTIEL | Transition HTTP/DB vérifiée ; accusé, pièces et notification complète non vérifiés. |
| 1–5 | Décider après avis, consolidation et commentaire P1 | coordination | web/ctc_views.py::CTCValidationActionView | CTCProcessus / AuditLog | FAIL | Contournement corrigé ; commentaire P1 non raccordé, décision finale désormais refusée. |
| 1–5 | Renvoyer, notifier SC, corriger et reprendre sans perte | dossiers | CTCValidationActionView | returned_to_sc_at / AuditLog | PARTIEL | Marqueur et commentaire existent ; reprise explicite et notifications SC non trouvées dans cette action. |
| 1–5 | Arbitrer et affecter une relance | delays | templates/ctc/app/components/delays_view.html | received_at | PARTIEL | Liste disponible ; calcul depuis réception, au lieu du vote sans rapport, non conforme au scénario C. |
| 1–5 | Décisions concurrentes non contradictoires | coordination | CTCValidationActionView | select_for_update | PARTIEL | Refus de seconde décision ajouté ; concurrence multi-processus PostgreSQL non testée. |
| 6 | Recevoir et générer un accusé daté | assistant_executif | CTCReceptionActionView | received_at / received_by | PARTIEL | Réception vérifiée en base ; aucun accusé documentaire généré dans cette action. |
| 6 | Déposer et contrôler le rapport de revue SC | dossiers | CTCReceptionActionView | sc_report_reference | PARTIEL | Référence persistée ; contrôle du contenu et dépôt de pièce non implémentés ici. |
| 6 | Décider sur accès temporaire et permission de revue | ctc_requests | CTCApproveRequestView | CTCOperationalRequest | PARTIEL | Commentaire et audit ajoutés ; notification appelée ; aucune permission technique accordée par cette vue. |
| 6 | Préparer PV et décisions, notifier | reunions | api/v1/meetings/views.py | ProcessusVerbaux | PARTIEL | Backend existant ; parcours manuel complet dans le shell ST non démontré. |
| 7 | Convoquer avec invités, rôles, confirmations et logistique | reunions | api/v1/meetings/views.py | Reunion / ReunionParticipant | PARTIEL | Formulaire ST : type, titre, date, lieu, ordre du jour ; pas de sélection des invités et rôles dans ce formulaire. |
| 7 | Constater les présences et transmettre au pôle 3 | reunions | apps/meetings/services/presence.py | Presence / PresenceSession | PARTIEL | Services et tests présents ; distinguer invitation, confirmation et présence effective. |
| 8 | Créer un plan, responsables, échéances | planning | templates/ctc/app/app.html | Tache | NON IMPLÉMENTÉ | Écran d’attente ; modèle Tache existant insuffisant pour prouver le parcours. |
| 8 | Affecter les examens à un expert mobilisé | exams | web/ctc_views.py::_initialize_ctc_reviews | Modèles Review | NON IMPLÉMENTÉ | Écran d’attente ; initialisation cherche encore les adhésions CTC historiques. |
| 8 | Confirmer état du poste 9, commenter consolidation, soumettre | planning | templates/ctc/app/app.html | Circuit de confirmation P1 non trouvé | NON IMPLÉMENTÉ | Responsabilité fixée par la matrice, parcours absent. |
| 8–9 | Auditer SC/GT et vérifier les livrables des sept tomes | deliverables | web/ctc_experts.py / st_workday.py | AuditLog / Tache | PARTIEL | Habilitations partielles ; catalogue des livrables du communiqué non raccordé au module. |
| 9 | Détecter rapport absent à J+14 après vote, relancer | alerts | templates/ctc/app/app.html | Date vote / sc_report_received_at | NON IMPLÉMENTÉ | Module d’attente ; liste des retards calculée depuis received_at. |
| 9 | Préparer rapport et suivre confirmation/correction | rapports | apps/governance/st_reports.py | STReport / STReportVersion | PARTIEL | Saisie, versions et PDF vérifiés ; workflow de confirmation du chef non trouvé. |
| 10 | Contrôler et confirmer indexation, codes, versions | ged | templates/ctc/app/components/ged_view.html | NormeVersion | PARTIEL | Bibliothèque en lecture ; préparation et confirmation documentaires incomplètes. |
| 10 | Consolider avis, transmettre au chef P1 | consolidation | CTCConsolidationActionView | consolidation_completed_at | PARTIEL | Contrôle des examens ajouté ; commentaire libre stocké dans validation_comment ; transmission P1 non trouvée. |
| 11 | Déposer PDF/PNG/JPG ≤10 Mo avec fiche | indexation | templates/ctc/app/components/indexation_view.html | indexed_at | NON IMPLÉMENTÉ | Lien vers dossiers ; indexation actuelle pose une date sans fiche de dépôt structurée. |
| 11 | Comparer/restaurer versions, rechercher tome/code/statut | versions | templates/ctc/app/components/ged_view.html | NormeVersion | PARTIEL | Versions existantes lisibles ; parcours contrôlé de restauration absent du shell. |
| 12 | Créer PTN et révisions avec justification | ptn | api/v1/st_views.py / st_operations.py | STRecord / STRecordRevision | PARTIEL | Versions et source disponibles ; valeur/unité/tome dans texte libre, pas de champs structurés. |
| 12 | Exporter registre, relations normes et priorité tome 0 | ptn | STBackendViewSet.ptn_register | STRecordRevision | PARTIEL | Registre JSON confirmé ; export utilisateur, liens norme-paramètre et règle de provisoire non raccordés. |
| 13–14 | Recevoir, rédiger et verser avis juridique | legal | apps/governance/st_legal.py / api/v1/st_legal_views.py | STLegalRequest / STLegalOpinion | PASS | Demande, avis motivé, double contrôle indépendant, versement au dossier et clôture testés sur copie isolée ; preuve `reports/poste13_legal/RECETTE_POSTE13_LEGAL.md`. |
| 13–14 | Confirmer ou retourner états financiers | financial | STBackendViewSet.confirm | STConfirmation | PARTIEL | Service et tests présents ; synthèse mensuelle et pièces non vérifiées de bout en bout. |
| 13–14 | Audit ST/admin avec contrôle indépendant | tracabilite | apps/governance/st_permissions.py::visible_st_journal | JournalMigration / AuditLog | PARTIEL | Périmètres de lecture ; complétude des événements historiques et tous actes système non démontrée. |
| 15–16 | Saisir engagement et dépense avec justificatif | financial / expenses | STBackendViewSet.create | STRecordRevision.amount | PARTIEL | Écritures décimales persistées par service ; module dépenses d’attente, justificatif fichier non prévu dans RevisionInput. |
| 15–16 | Cotisations, état mensuel et rapport avec pièces | contributions / statements | api/v1/payments/views.py | Paiement / Cotisation / STReport | PARTIEL | Backend historique et rapport manuel ; parcours ST de préparation et confirmation incomplet. |
| 15–16 | Calculer des montants officiels de jetons | contributions | apps/payments/models.py | JetonPresence | BLOQUÉ PAR DÉCISION MÉTIER | Montants, conditions et plafonds officiels non fournis ; ne pas transformer une règle de test en droit acquis. |
| 17 | Programme et sessions de formation, supports, évaluations | training | templates/ctc/app/app.html | Non raccordé | NON IMPLÉMENTÉ | Écran d’attente. |
| 17 | Supervision comptes, incidents, sauvegardes, adoption | accounts / backups | templates/ctc/app/app.html | Modèles existants partiels | NON IMPLÉMENTÉ | Modules ST d’attente ; indicateurs personnels ne remplacent pas la supervision opérationnelle. |
| 18 | Créer/attribuer/réinitialiser/désactiver un compte | accounts | apps/governance/st_operations.py::nominate_batch | User / MandatOrganisation | PARTIEL | Nomination réservée administrateur habilité ; poste 18 n’est pas automatiquement administrateur Django. |
| 18 | Modification coordonnateur avec approbation distincte | accounts | templates/ctc/app/app.html | Circuit spécifique non trouvé | NON IMPLÉMENTÉ | Ne pas attribuer un droit additionnel par supposition. |
| 18 | Sauvegarder et restaurer en environnement isolé | backups | templates/ctc/app/app.html | Base et médias | NON IMPLÉMENTÉ | Écran d’attente ; copie de recette SQLite ne prouve pas la restauration complète médias/configuration. |
| 18 | Drive et incidents jusqu’à résolution | backups | templates/ctc/app/app.html | DriveSyncAttempt | PARTIEL | Paramètres/services existants ; parcours du poste non raccordé au module. |
| 19 | Rédiger, relire, corriger, valider puis publier | communication | templates/ctc/app/app.html | CommuniqueOfficiel / dispatch | NON IMPLÉMENTÉ | Module ST d’attente ; existence des services de diffusion ne prouve pas ce circuit de relecture. |
| 19 | Demande usager, réponse, transmission, clôture | usagers | templates/ctc/app/app.html | Circuit non raccordé | NON IMPLÉMENTÉ | Écran d’attente. |
| Tous | Produire rapport institutionnel depuis les sources autorisées | rapports | apps/governance/st_reports.py | STReportVersion | PARTIEL | 19 créations et exports PDF testés par API ; sections saisies manuellement, extraction automatique non trouvée. |
| Expert + bureau SC + DNR + coordination | Changement officiel de sous-commission | profil / admissions | apps/governance/phoenix_runtime.py | AffectationSousCommission / demandes | PARTIEL | Parcours F non exécuté : distinct de la demande d’accès temporaire ST. Aucune autorité DNR inventée. |

## Livrables des annexes visualisées (pages 13–14 du PDF local)

| Tome | Livrables attendus à raccorder au suivi du poste 9 |
|---|---|
| 0 | NT-SC-001 à 003, méthodes d’essai de référence, registre PTN, schéma d’évaluation de conformité |
| 1 | Séries NT-IT-RO-001 et NT-IT-POA-001 (P0 à P9), annexe nationale Eurocodes ponts, guides, catalogue de chaussées, CCT |
| 2 | NT-GF-001 et 002, annexe nationale EN 1997, guide pentes/soutènements, manuel anti-érosion, abaques régionaux |
| 3 | NT-OH-001 et 002, règlement de sûreté des barrages, guide hydraulique, atlas pluviométrique, dalots types |
| 4 | Cinq normes (électricité BT, foudre, incendie actif, réseaux enterrés, plomberie), guides, manuel de maintenance, CCT techniques |
| 5 | NT-ESS-001, seuils de rejet de chantier, guide sécurité, manuel EIES, clauses ESS types |
| 6 | NT-BAT-001, règles simplifiées, règlement incendie ERP, annexes nationales Eurocodes, guide parasismique |

Le registre PTN et les méthodes d’essai sont prioritaires : leur absence laisse provisoires les normes des autres tomes selon l’annexe. Aucune règle automatique de dépendance paramètre/norme n’a été trouvée dans le registre actuel.

Contradictions conservées : la page 14 qualifie le Tome 4 d’intitulé «proposé» et contient une référence à un lancement le 19 octobre, tandis que la couverture est datée du 24 octobre. La matrice v3 fournie retient SC-ETR ; ne pas transformer ces mentions anciennes en nouvelle décision de gouvernance. Le nombre de livrables n’est pas le nombre de groupes ou d’experts.

Correction après recette : la création de réunion du poste 7 était refusée (403), puis a été autorisée pour ST/CTM/WG et vérifiée depuis le formulaire. Le reste du circuit de convocation reste PARTIEL. La saisie PTN après correction du contrat HTTP est aussi vérifiée PC/mobile.

## Mise à jour du 1er novembre 2026 — GED du poste 11

Le diagnostic ci-dessus correspond à l’audit initial et n’est pas une photographie automatiquement actualisée de tous les modules. Le lot GED a depuis ajouté le dépôt privé contrôlé, l’indexation sur rapport réel, les codes autorisés par le chef, les versions, la comparaison, la restauration, les anomalies et leur résolution. Les anciens constats d’absence de ces fonctions pour le poste 11 sont remplacés par cette nouvelle recette ciblée.

Le parcours réception → rapport réel → autorisation du code → indexation du poste 11 → confirmation documentaire du poste 10 → validation d’entrée par la coordination a été exécuté sur copie isolée. La norme reste à RECEPTION après l’indexation ; seule la coordination la fait passer à l’étape suivante. Aucun PASS global des 19 missions n’est déduit de ce résultat.

Références actuelles : [recette du poste 11](../poste11_ged/RECETTE_POSTE11.md), [design system](../poste11_ged/DESIGN_SYSTEM.md), [contrôle visuel des 19 postes](../poste11_ged/RAPPORT_UI_19_POSTES.md), [limites et fonctions non opérationnelles](../poste11_ged/FONCTIONNALITES_NON_OPERATIONNELLES.md).
