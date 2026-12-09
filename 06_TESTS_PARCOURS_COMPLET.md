# 06 — Tests et parcours complet

## Tests exécutés

- Tests nouveaux P1-P3 : 41/41.
- Suites affectations/réunions/profils historiques réconciliées : 50/50.
- Suite complète isolée finale : **824 réussis, 0 échec, 18 E2E désélectionnés, 7 subtests réussis**.
- Migrations : `makemigrations --check` sans dérive; plan de migration généré.

## Parcours d’acceptation institutionnelle

1. Inscrire ou préparer un expert fictif.
2. Demander une affectation SC/GT.
3. Faire approuver par une autorité distincte.
4. Vérifier l’ancien et le nouveau rattachement dans l’historique.
5. Créer ou ouvrir une tâche et sa version normative exacte.
6. Produire et transmettre le livrable.
7. Programmer une réunion SC/GT.
8. Rejoindre, émarger, activer audio/vidéo/chat.
9. Voter et générer le PV sans promotion institutionnelle automatique.
10. Faire réceptionner le dossier CTC.
11. Contrôler pièces et indexation/codification.
12. Exécuter SIG, examens, correction, FEC avec preuves.
13. Consolider et valider explicitement.
14. Transmettre et réceptionner au Pilotage.
15. Vérifier auteur, date, version, mandat, décision et pièces.

## Recette SC-IT complémentaire

Président SC + responsable GT + deux experts distants + document + réunion audio/vidéo/chat. La sortie attendue est un PV, des votes, un document téléchargeable et un historique complet, sans modification de données officielles.

## Résolu dans la campagne finale

1. L’ancien alias `/phoenix/` retourne une réponse explicite lorsqu’aucun référentiel n’est configuré.
2. Les tests Norme n’invoquent plus `migrate` pendant une campagne `--no-migrations`.
3. Le test Playwright utilise les ressources locales du dépôt et attend l’état asynchrone réel.
4. La base de test est fichier-isolée afin d’éviter le partage inter-thread SQLite du serveur live.

La recette réelle caméra/micro/chat reste à exécuter sur un environnement LiveKit autorisé avec clients distants; elle ne peut être remplacée par un test unitaire.
