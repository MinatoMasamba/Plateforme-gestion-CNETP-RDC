# Brief commun — audit du 23 novembre 2026

Audit en lecture seule : ne modifier aucun code applicatif, compte réel, mandat, dossier officiel ou base locale. L'application des migrations demandée séparément est réservée au directeur et précède les essais.
Chaque auditeur écrit UNIQUEMENT son rapport assigné. Aucun envoi de mail ni notification réelle. Aucun service externe, installation, seed ou restauration réelle. Les tests existants ne sont permis que sous settings isolés fournis par le directeur ; sinon demander au directeur leur exécution centralisée. Ne lancer aucun pytest concurrent sans isolation explicite des fichiers.

Distinguer TROIS référentiels : 19 sous-rôles historiques CTC en quatre pôles ; 19 postes nominatifs ST v3 (sous-rôles différents et coordination + quatre pôles) ; référentiel Phoenix de 24 postes/cinq pôles. Aucun droit déduit d'un nom ou d'une correspondance.
Les extraits de rapports transmis par l'utilisateur sont des hypothèses externes, sans preuve d'exécution ici. Vérifier les lignes actuelles et rechercher les voies alternatives avant de conclure à une absence. La documentation React obsolète ne décrit pas la surface Django actuelle.

## Méthode et preuves
Étudier fonctionnalités, interface, métier, technique, permissions serveur et usage professionnel. Examiner cinq cas : normal, incomplet, interdit, erreur plausible, retour/correction. Identifier les refus légitimes.
Qualifications exclusives : CODE (lecture avec fichier:ligne), VISIBLE (rendu navigateur réellement observé, jamais simple gabarit lu), TESTÉ (exécution et résultat conservés), NON TESTÉ, INDISPONIBLE, À ARBITRER. Ne pas qualifier de bug démontré une prédiction non exécutée. Définir P0-P3 et confiance élevé/moyen/faible. Pas de noms de titulaires, emails réels, mots de passe, jetons ou configuration secrète dans les rapports.

## Rapport indépendant — dix rubriques
1 Identification (n°, poste, sous-rôle, pôle, modules) ; 2 Mission professionnelle ; 3 Fonctionnalités constatées ; 4 Fonctionnalités manquantes (besoin, source, attendu, actuel, preuve, conséquence) ; 5 Problèmes d'interface ; 6 Bugs/incohérences (module, reproduction, preuve, gravité, confiance) ; 7 Permissions ; 8 Expérience utilisateur ; 9 Recommandations sans correction ; 10 Verdict justifié parmi les cinq choix de la demande.
Un verdict CODE seul ne doit jamais annoncer « Fonctionnel et vérifié ». Mentionner précisément les limites et les cinq cas non exécutés.
Envoyer au directeur : périmètre, constats importants, preuves, contradictions possibles, tests nécessaires et verdict.
