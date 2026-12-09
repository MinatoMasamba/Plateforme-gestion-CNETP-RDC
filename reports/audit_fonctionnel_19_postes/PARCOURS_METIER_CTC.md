# Parcours métier CTC

Date : 31 octobre 2026. Périmètre : code courant, copie SQLite isolée, comptes de capture ; aucun envoi réel.

**Aucun PASS métier global.** Une preuve API ou une capture seule reste PARTIELLE selon les dix critères demandés.

| Scénario | Responsable et chaîne attendue | Résultat actuel | Statut |
|---|---|---|---|
| A | Vote GT >75 % → poste 6 réception → rapport SC → poste 11 indexation → coordination entrée → pôle 1 affectation → experts et pôle 3 avis → pôle 2 consolidation → chef P1 commentaire → coordination décision | Séquence réception/rapport/indexation/entrée exécutée sur norme synthétique ; vote non exécuté. Affectation P1 et commentaire absents. Refus des décisions prématurées vérifié. | PARTIEL |
| B | Coordination renvoi motivé → notification SC → corrections/version → reprise → nouvelle décision | Marqueur de renvoi présent ; reprise explicite et notification SC non trouvées dans la vue. Anciennes versions ne sont pas supprimées par cette vue. | FAIL |
| C | Vote → J+14 sans rapport → poste 9 relance → chef 8 → coordination arbitrage | Calcul actuel depuis réception ; module relances absent. Date de vote manquante doit rester indéterminée, pas «à l’heure». | FAIL |
| D | Poste 7 convocation → invités → présence constatée → poste 6 PV → validation → pôle 3 | Backend réunions et tests existants ; formulaire ST incomplet pour invités, rôles, confirmation et PV. LiveKit configuré séparément, pas certifié en production. | PARTIEL |
| E | Préparateur → sources autorisées → rapport → validateur → destinataire → export | Rapport manuel/version/PDF vérifiés pour 19 postes ; pas d’agrégation métier ni de workflow général de validation. | PARTIEL |
| F | Expert → bureau SC → notification ST → DNR/SG-ITP → confirmation coordination → profil tracé | Parcours complet non exécuté ; rôles et autorités à vérifier dans les circuits d’admission existants. | PARTIEL |

Préconditions vérifiées : pas d’indexation avant référence de rapport ; pas de consolidation avant examens terminés ; pas de validation finale sans entrée/examens/consolidation ; refus explicite tant que le commentaire P1 n’est pas raccordé. Phoenix doit passer par son propre moteur.

Concurrence : verrous transactionnels existants et refus des doubles décisions ; SQLite ne suffit pas à certifier deux décisions simultanées sur PostgreSQL.
