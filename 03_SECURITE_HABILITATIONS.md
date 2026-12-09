# 03 — Sécurité et habilitations

## Failles confirmées puis corrigées

1. **Critique — élévation CTC vers Président Pilotage**
   Les écritures sur `PilotageMembreship` exigent désormais une permission explicite ou un président légitime et produisent un audit.

2. **Haute — exposition des données des amendements publics**
   Identité, courriel, organisation et notes internes sont exclus des serializers publics.

3. **Haute — revue publique par tout compte authentifié**
   La revue exige une coordination CTC mandatée; l’auteur de la revue vient du compte connecté.

4. **Haute — auto-affectation accordant accès et vote**
   L’auto-affectation crée une demande `ExpertAssignmentChange`; elle ne change plus les droits.

5. **Haute — comptes publics avec périmètre LEGACY global**
   Le périmètre est vide pour les comptes sans rôle/mandat/affectation active.

6. **Haute — rollback par compte non autorisé**
   Le rollback est soumis aux permissions d’édition et au périmètre du dossier.

7. **Haute — réunion pouvant fabriquer un vote institutionnel**
   Lien norme–CTM–GT cohérent, affectation active, présence réelle, gestionnaire interdit de s’auto-émarger/voter; la clôture ne produit plus de transition institutionnelle.

8. **Haute — médias sensibles servis directement**
   CV, preuves, JO et versions passent par des endpoints autorisés; Django et Nginx ne servent plus tout `/media/` en direct.

## Risques résiduels corrigés lors de la contre-revue

- ancien flag `is_ctc_staff` ignoré lorsqu’une politique ST active exige un mandat ;
- workspace de norme filtré par périmètre ;
- invitations de réunion obsolètes refusées pour détail, check-in et token LiveKit.

## Tests

`tests/test_confirmed_security_regressions.py` couvre les huit failles et les trois risques résiduels. Les suites ciblées sécurité/fondations passent.

## Risque restant

Une revue sécurité doit être rejouée après toute migration ou modification future des permissions. Les règles institutionnelles ACGT, adoption et vente restent non activées.
