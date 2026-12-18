---
name: cnetp-design
description: Concevoir, intégrer ou auditer une interface CNE-ITP Django ou Flutter, reproduire une maquette, corriger un défaut responsive ou comparer les deux rendus. Hors tâches purement serveur.
license: Propriétaire CNE-ITP
metadata:
  source: cnetp
  commit: local
  audit: 2026-12-16
---

# Conception et revue CNE-ITP

Résoudre les chemins depuis la racine. Lire [DESIGN.md](../../../DESIGN.md) et choisir la mission dans [les prompts](../../../docs/design/prompts.md). Respecter le périmètre demandé, y compris une revue sans modification.

## Avant de coder

1. Repérer la route, le rôle, les droits, le composant source et un écran voisin réussi. Ouvrir l’existant s’il est accessible. Relever ce qui doit rester stable. En présence d’une référence, distinguer ce qu’elle montre de ce qui reste à déduire. Si une maquette structurée est accessible, lire ses variables, contraintes, composants et variantes.
2. Formuler un bref plan avec le modèle de mission. Décrire le premier regard, l’action principale, les groupes, le passage au mobile et les états pertinents. Pour une retouche, quelques lignes suffisent.
3. Critiquer le plan. Que voit-on avant de défiler ? Quel élément concurrence la tâche ? Que se passe-t-il avec un titre de trois lignes, sans résultat ou sans autorisation ? Éliminer les ornements sans fonction et résoudre les ambiguïtés avant l’intégration.

## Intégrer et vérifier

- Réutiliser les composants locaux et le thème du rôle. Garder les contrats, les routes, les contrôles d’accès et les données existants. Ne pas importer une pile React pour imiter un exemple. Si un connecteur de maquette ou de documentation est disponible et utile, limiter la lecture à la ressource concernée. Garder les données privées en local.
- Pour une réalisation, exécuter les tests ciblés et ouvrir l’application réelle avec des données de test. Utiliser Playwright ou le navigateur disponible. Capturer ordinateur et mobile, exercer l’action principale, son retour et les états pertinents. Vérifier ressources, erreurs console, clavier et défilement. Sur Flutter natif, compléter par un appareil ou émulateur pour les comportements propres au système.
- Ouvrir les images produites. Comparer à la référence au même état. Examiner d’abord hiérarchie et géométrie, puis texte, couleurs, icônes et focus. Corriger les écarts observés par petits groupes, rejouer le parcours et refaire les captures concernées. Respecter le nombre de passes demandé. En audit seul, documenter les corrections proposées.
- Pour la parité, aligner rôle, données, thème et dimensions entre Django et Flutter. Identifier les différences voulues et les fonctions absentes. Une capture Flutter Web établit seulement le rendu Web.
- Consigner les preuves dans le modèle de revue. Si la vision manque, exploiter les mesures et tests puis fournir les captures à examiner. Si la page est inaccessible, redirigée, non stylée ou non inspectée, signaler précisément ce qui reste à vérifier. Une compilation, une capture seule ou un contrôle automatique réussi ne valide jamais l’apparence.
