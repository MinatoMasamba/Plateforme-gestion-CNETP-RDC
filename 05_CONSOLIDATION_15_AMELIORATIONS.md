# 05 — Consolidation des 15 améliorations

## Réalisations testées

### Priorité 1

- **Transfert/historique (01-02) :** `ExpertAssignmentChange`, service atomique LEGACY/Phoenix, demande distincte de l’approbation, ancien/nouveau rattachement, dates, motif, preuve, décision, approbateur, travaux liés et audit.
- **Codification (04-09) :** règle configurable validée, réserve concurrente, code provisoire/officiel, doublons normalisés, mandat CTC confirmateur, lien dossier d’origine et événements immuables.
- **Profils (10) :** profil ne modifie plus silencieusement une affectation; l’identité est séparée de l’approbation.
- **CTC (11) :** preuve SIG, validation finale, consolidation avant transmission, preuve FEC, reprise d’un dossier retourné et données conservées.

### Priorité 2

- endpoint `tasks/workspace` réunissant tâche, norme, version exacte, production attendue, destinataire, prochaine étape, historique et notifications ;
- prise en compte des affectations officielles actives ;
- liens d’interface dans l’espace expert existant.

### Priorité 3

- simulation à choix multiples avec score et 14 étapes ;
- séparation des modèles officiels, test d’invariance ;
- provenance ACGT ajoutée sans créer de droit implicite.

### Nouvelles fonctions sous réserve

- adoption partielle/intégrale : uniquement spécifiée, non activée ;
- vente : non activée, sans paiement normatif réel ;
- expert indépendant/accrédité : non activé ;
- point 14 : à préciser.

## Courrier SC-IT du 3 décembre 2026

Il est intégré comme activité prioritaire. La recette doit couvrir :

1. accès distant ;
2. réunion spontanée SC/GT ;
3. commandes actives et erreurs visibles ;
4. audio, caméra et messagerie ;
5. dépôt/téléchargement autorisés ;
6. matrice des droits SC/GT ;
7. guide et formation ;
8. point focal, calendrier et preuves ;
9. outils transitoires uniquement après décision.

## Risques

La cohérence de code est améliorée, mais une migration de production et une recette avec comptes SC-IT réels/fictifs restent obligatoires.
