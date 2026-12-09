# Plan de corrections et critères de réception

Aucune correction exécutée par cet audit. Les intitulés ci-dessous sont des lots recommandés ; calendrier et responsables restent à nommer. Ne pas transformer une recommandation en habilitation.

| Ordre | Lot | Action | Critère de réception |
|---|---|---|---|
| 1 | Confidentialité et décision | AC-01,02,21 : permissions par action et objet, représentation publique minimale, rôle/assignation/gel/phase/circuit sur validation | Les sondes d’anomalie deviennent des tests de refus/conformité ; un non-autorisé ne lit pas les coordonnées et ne valide pas l’examen ; les acteurs légitimes gardent leur parcours |
| 2 | Cohérence du circuit | AC-03..08 : service unique d’introduction, états de retour/réexamen, admissibilité recalculée, sortie atomique | Dossier fictif valide atteint Pilotage une fois ; refus/renvoi bloquent l’envoi ; échec macro annule toute sortie ; examens créés indépendamment de l’écran d’entrée |
| 3 | Gestes métier et vérité du suivi | AC-09,11,12 : accès décision/relecture, finance issue des données, actions raccordées, modules indisponibles honnêtes | Cliquer depuis l’assignation permet la décision autorisée et sa relecture ; chaque montant est explicable par des écritures ; Nouvelle ligne crée un brouillon réel ou est explicitement indisponible |
| 4 | Métadonnées GED | AC-14,15 : périmètre de recherche et calcul des doublons entre dossiers | Non-ST refusé ; trois versions licites sans faux doublon ; un vrai conflit entre dossiers détecté ; aucune version historique supprimée |
| 5 | Exploitation et preuve | AC-16..18,20 : stockages/volumes, contrôles sans assert, échecs/rétention, mandat historique, analyses corrigées et motif cohérent | Reprise isolée complète documentée et datée ; fichiers privés retrouvés ; contrôles actifs sous tout mode supporté ; acte relié au mandat au moment où il a eu lieu |
| 6 | Interface de l’onglet Réunions | Parcours création → invitation → détails → rejoindre la salle ; accès immédiat après création quand les règles de la réunion le permettent ; états, erreurs et retours lisibles | Parcours réellement exécuté par les profils autorisés ; réunion retrouvable après création ; commande Rejoindre fonctionnelle ou indisponibilité expliquée ; captures avant/après desktop/mobile, clair/sombre ; fermer la salle ne clôture pas automatiquement la réunion |
| 7 | Fonctionnalités à décider | SIG, planning/matrices, communication/usagers et comptes/incidents | Exigence et habilitation approuvées avant réalisation ; parcours de recette distinct pour chaque fonction ; pas de pouvoir déduit d’un titre |
| 8 | Ergonomie | Libellés professionnels, filtres accessibles, navigation mobile/thèmes, contraste | Vérification au clavier et téléphone, clair/sombre, fichiers et formulaires ; aucun certificat Flutter déduit du web |

## Vérification visuelle obligatoire pour chaque interface

Visualiser → capturer → corriger le défaut observé → visualiser et capturer de nouveau. Si le résultat reste insatisfaisant, reprendre la boucle avant de passer à la suite. Cette règle s’applique à tous les lots comportant une interface, avec vérification desktop/mobile et clair/sombre.

Une compilation, un test automatisé ou une capture isolée ne suffit pas : exécuter aussi le geste métier, vérifier son résultat enregistré et les refus côté serveur. Conserver les preuves dans un sous-dossier propre à l’exécution, sans écraser celles de l’audit initial. Détail des six lots de réalisation : [PLAN_COMPLETION.md](PLAN_COMPLETION.md).

## Vérifications complémentaires indispensables

Parcours intégré expert→SC→vote/PV→réception→GED→examens→FEC→Pilotage→actes finaux ; reprise complète et persistance privée ; PostgreSQL/concurrence ; délivrabilité externe ; accessibilité complète ; parité et hors-ligne Flutter. Ces activités exigent leur instance isolée et leurs prérequis, sans manipulation de dossiers officiels.

Les trois échecs liés au harnais ne doivent pas être corrigés dans le code métier : fournir des données de référence/ressources de test adaptées et neutralisées. Le conflit PV404/400 doit être arbitré avant d’adapter le contrat ; ne pas donner un flag global pour obtenir un code HTTP attendu.
