# 08 — Verdict de mise en production

## Verdict

**PRÊT POUR VALIDATION DE RECETTE INSTITUTIONNELLE, NON ENCORE AUTORISÉ POUR MISE EN PRODUCTION.**

Le périmètre corrigé est substantiellement consolidé et peut être préparé pour une livraison de contrôle limitée, mais aucune activation officielle ne doit avoir lieu avant les conditions ci-dessous.

## Progrès prouvé

- failles critiques/hautes confirmées corrigées avec tests ;
- trois régressions prioritaires corrigées ;
- transfert et historique d’affectation mis en œuvre ;
- codification commune configurable mise en œuvre sans inventer la nomenclature ;
- transition automatique vote→statut institutionnel supprimée ;
- SIG, validation finale, FEC et reprise CTC raccordés ;
- workspace expert et simulation isolée ajoutés ;
- 824 tests passent, avec 18 E2E explicitement désélectionnés.

## Verrous avant production

1. Exécuter les migrations sur une copie isolée puis vérifier restauration.
2. Rejouer la suite après migration réelle, sans `--no-migrations`.
3. Réaliser la recette SC-IT complète, dont audio, caméra, chat, documents et reprise réseau.
4. Confirmer les décisions institutionnelles du rapport 07.
5. Exécuter une revue sécurité finale après merge des correctifs.
6. Valider sauvegarde, rotation des secrets, stockage privé des médias et configuration LiveKit.
7. Obtenir validation fonctionnelle de la SC-IT, de la CTC et du Pilotage.

## Go / No-Go

- **Go limité en recette :** oui, sur base isolée avec comptes fictifs.
- **Go production globale :** non, tant que la recette institutionnelle n’est pas signée.
- **Go module facultatif isolé :** seulement après revue du module et sans masquer les fonctions bloquées.

Aucun déploiement n’a été effectué pendant cette mission.
