# Circuit des normes, notes techniques, INEA et espaces temporaires

## Demande et source
- Orientation du demandeur : avis individuels sans rédaction directe ; rédaction/consolidation réservées au secrétaire GT ; réunions, convocations, votes et validations traçables ; responsabilités explicites ; assistance progressive sous contrôle humain.
- Source lue : `/home/minato/Téléchargements/Proposition_INEA_Cabinet_CNE_ITP_10_12_2026_V2.pdf`, 10 pages, proposition non validée. Pages 3–4 : répartition expert/secrétaire/président/rapporteur ; pages 7–8 : outils autorisés, sources, audit et validation humaine.
- Ajout : SC/CTM temporaires de mission ou d’exercice, fermeture à échéance, conservation des travaux et journal pour analyse.

## État vérifié le 12 décembre 2026
Base locale : 8 CTM, 38 WG, 35 normes LEGACY, 20 mandats Phoenix actifs. Aucun secrétaire WG ni président/secrétaire/rapporteur CTM dans les champs historiques. Les mandats Phoenix ne sont pas des nominations LEGACY et ne sont pas recopiés.
Les notes techniques existantes sont des messages privés ; elles sont conservées.
L’API autorise actuellement l’écriture des versions à tout expert du périmètre. Les normes et les conférences possèdent déjà des contrôles de versions, invités et votes, à compléter plutôt qu’à dupliquer.

## Questions en attente
1. Référence officielle et correspondances nominatives compte/SC/GT/fonction pour activation.
2. Envoi des convocations réservé au président/vice-président, préparation par le bureau, ou maintien du droit de convocation pour le bureau ?
Aucune nouvelle nomination ne sera inventée.

## Lots de réalisation
1. Notes scientifiques figées (observation/recommandation/RAS), version et auteur, réponse motivée du secrétaire avec révision, tableau des avis et contributions manquantes.
2. Règle serveur de rédaction GT et capacités utilisées par l’interface ; lecture/note restent accessibles aux experts habilités.
3. Assistance INEA : brouillons sourcés, distinction trame documentaire / IA, relecture tracée, aucune application ou transmission automatique. Fournisseur externe configurable ; aucun appel réel pour les tests.
4. Responsabilités et réunions : rendre les droits existants explicites, contrôler périmètres/dates, améliorer les préparations et conserver la séparation entre votes et validation normative. Répartition d’envoi en attente de clarification.
5. SC/CTM temporaires : calendrier validé, restrictions serveur à échéance indépendantes du planificateur, état fermé et archive d’analyse conservée. Mission/exercice distincts ; aucun effacement automatique.
6. Tests API négatifs/positifs et cohérence des migrations ; vérification visuelle web/mobile ; compte rendu de ce qui est actif, bloqué et non déployé.

## Réalisation et limites
- Règle serveur : rédaction/consolidation, verrouillage, retour de version et téléversement d’images réservés au secrétaire GT actif et désigné, pendant les phases de rédaction. Les versions et blocs scientifiques sont en lecture seule dans les administrations génériques.
- Notes techniques : onglet dédié, dépôt individuel associé à la version examinée, réponse motivée avec contrôle de révision, indicateurs de contribution et références explicites des avis dans une version consolidée. La note et sa réponse ne créent pas de version normative. Le RAS peut être déposé sans argumentaire ; les actions masquées par les droits restent effectivement invisibles malgré les styles des conteneurs flex.
- SC temporaires : formulaire `/dashboard/administration/sc-temporaires/`, mission ou exercice, ouverture/fermeture datées, accès métier bloqué à échéance. Un exercice ne peut pas être adopté, homologué ou publié dans le circuit officiel.
- Archive privée ZIP : manifeste et empreinte SHA-256, normes et versions, notes, votes, réunions, messages liés, pièces et images disponibles, journaux métier et administration, identités minimales. Les pièces manquantes sont signalées dans le manifeste ; les données originales sont conservées. Les documents normatifs temporaires nouvellement déposés sont privés.
- Les appels de réunions, jetons de visioconférence, activités personnelles et messages liés contrôlent l’ouverture du périmètre. La tâche de fermeture termine les réunions actives. Une panne média laisse l’archivage en attente de reprise, avec accès déjà fermé par la date.
- Flutter : capacité d’écriture reçue du serveur et dépôt d’avis/RAS ; pas de parité complète des nouvelles fonctions d’administration ou d’archivage.
- **Instruction du demandeur : poursuivre sans INEA.** `INEA_ENABLED=False` : panneau masqué et nouvelles routes de brouillons refusées. Le travail préparatoire reste désactivé pour une phase ultérieure ; aucun fournisseur IA externe n’a été appelé pendant la recette.
- Les nominations réelles ne sont pas modifiées. Leur activation et la politique de convocation restent conditionnées aux informations officielles demandées plus haut. Aucun mandat Phoenix n’est converti en nomination LEGACY.

## Vérifications
- Suite ciblée finale : 69 tests réussis (notes, SC temporaires, images, administration, responsables de réunions, conférences, refus INEA désactivé).
- Après désactivation INEA : 13 tests notes/SC réussis ; recette navigateur sans INEA réussie avec deux notes, deux versions dont une consolidation manuelle, archive créée et accès expert refusé après échéance.
- Contrôle supplémentaire des images privées dans l’archive : réussi. Erreur `static` dans le template historique corrigée et test de rendu de `/app/` réussi après correction.
- Flutter : 17 tests éditeur et analyse du fichier modifié réussis pendant ce chantier.
- Captures ordinateur/mobile et script reproductible : `reports/editorial_workflow/` et `scripts/check_editorial_workflow_browser.py`. Recette adaptée à l’onglet dédié avec notes et document côte à côte. Base de recette temporaire supprimée automatiquement ; aucun utilisateur de démonstration ajouté à la base locale.
- Base locale sauvegardée dans `.local_backups/`, migrations governance 0055, norms 0018–0021 et mobileapp 0007 appliquées. Les dernières migrations intègrent aussi les ajouts de notes présents dans le dossier partagé.

## Exploitation
Serveur local demandé : port 8001. Surveillance locale :
```bash
mon_env/bin/python manage.py close_temporary_sc --watch --interval 30
```
Pour le serveur distant, installer cette commande sous un gestionnaire de processus, une exécution cron chaque minute, ou utiliser la tâche Celery Beat déclarée dans les réglages. Une configuration Beat seule ne démarre pas de worker ni de planificateur. Sans tâche active, l’échéance bloque déjà les accès, mais l’archive attend le prochain passage ou la consultation d’administration.

Les travaux locaux d’autres sessions sont préservés. Aucun commit, push ni déploiement distant n’est effectué pour ce chantier.
