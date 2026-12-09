# Matrice des permissions

Date : 31 octobre 2026. Périmètre : code courant, copie SQLite isolée, comptes de capture ; aucun envoi réel.

**Aucun PASS métier global.** Une preuve API ou une capture seule reste PARTIELLE selon les dix critères demandés.

| Acteurs | Consultation | Création/modification | Confirmation | Validation finale | Audit |
|---|---|---|---|---|---|
| 1–5 | Circuit ST, sources autorisées | Entrée, décision motivée ; rapports manuels | Une décision suffit selon matrice | Réservée ; actuellement bloquée par circuit P1 absent | Portées institutionnelles et historique personnel distincts |
| 6 | Réception, demandes, réunions autorisées | Réception/rapport SC, décision sur demande | Approbation de demande ne crée pas de droit | Refusée | Historique propre |
| 7 | Réunions autorisées, annuaire | Création ST/CTM/WG raccordée et testée ; Pilotage refusé | Pas de validation normative | Refusée | Historique propre |
| 8 | Pôle 1 et SC/GT autorisés | Planification/affectations non raccordées | États P1 non raccordés | Refusée | SC/GT et pôle : complétude à vérifier |
| 9 | Son travail et suivi autorisé | État et relances non raccordés | Refusée | Refusée | SC/GT autorisés, lecture seule |
| 10 | Pôle 2 | PTN et consolidation sous préconditions | Travaux de membres, pas ses propres saisies | Refusée | Journal du pôle |
| 11 | File documentaire éligible | Marquage indexation ; dépôt GED absent | Refusée | Refusée | Historique propre |
| 12 | Ses PTN / registre confirmé | Préparation et versions PTN | Refusée | Refusée | Historique propre |
| 13–14 | Pôle 3 et audit croisé autorisé | Demandes et avis juridiques opérationnels ; écritures accessibles | États des membres ; l’auteur ne peut pas confirmer son propre avis | Refusée | `ctc_legal` sur la demande et le dossier ; ST/admin ; contrôle propre interdit |
| 15–16 | Finances autorisées | Écritures financières préparées | Réservée aux co-chefs | Refusée | Historique propre |
| 17 | Pôle 4 | Fonctions du pôle promises mais modules absents | Circuit non raccordé | Refusée | Journal du pôle |
| 18 | Technique autorisée | Nomination exige aussi habilitation admin Django ; pas acquise par le poste | Approbation coordonnateur distincte non raccordée | Refusée | Ses opérations lues par co-chefs P3 |
| 19 | Communication/usagers | Modules non raccordés | Validation coordination requise pour décisions normatives | Refusée | Historique propre |

Sources : `st_matrix.py::mandate_capabilities`, `st_spaces.py::allowed_views_for_post`, `st_permissions.py`, `st_operations.py`, `api/v1/permissions.py`, vues des actions. La matrice décrit les contrôles constatés et les écarts, pas un octroi de droits.

Tests négatifs ciblés : URL étrangère refusée ; dossier non affecté refusé au PTN ; modification autre pôle refusée ; confirmation propre interdite ; future nomination sans accès ; écriture bloquée si plateforme gelée. Voir journaux pytest pour résultats réellement exécutés.


## Mise à jour du 1er novembre 2026 — GED du poste 11

| Opération GED | Poste 11 | Chef du pôle 2, poste 10 | Coordination |
|---|---|---|---|
| Consulter la file des dossiers reçus non indexés | Oui | Oui | Lecture |
| Consulter les indexations et fichiers préparés | Périmètre personnel et file partagée à préparer | Ensemble du pôle | Lecture autorisée |
| Déposer PDF/PNG/JPG privé, 10 Mio maximum | Oui, avant validation d’entrée | Oui | Non dans le service GED |
| Indexer et créer une nouvelle version | Oui, si rapport réel, source vérifiée, code autorisé et absence d’anomalie bloquante | Oui | Non |
| Autoriser un code documentaire | Non | Oui, norme + SC + référence officielle | Non dans le service GED |
| Confirmer ou retourner la version courante | Non | Oui, commentaire obligatoire | Non dans le service GED |
| Comparer / restaurer en nouvelle version | Oui dans son périmètre, avant sortie de préparation | Oui | Lecture de comparaison ; pas d’écriture GED |
| Valider l’entrée / valider la norme | Non | Non | Autorité distincte selon le circuit |
| Supprimer une ancienne entrée GED par API | Non | Non | Non |

Contrôles : services `apps/governance/st_ged.py` et API `/api/v1/st/ged/`. Un compte superuser affecté au poste 11 ne contourne pas ces contrôles métier. Les autres permissions et circuits ne sont pas remplacés par cette matrice ciblée.
