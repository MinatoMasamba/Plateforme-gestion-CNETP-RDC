# Prompts de design CNE-ITP

## Instruction commune pour un agent externe

> Depuis la racine, lis AGENTS.md, .agents/skills/cnetp-design/SKILL.md et DESIGN.md. Applique la mission ci-dessous. Identifie le rôle, la tâche et le composant réel. Propose une hiérarchie puis critique-la avant de coder. Vérifie ce que tu livres sur les deux formats et distingue les observations des hypothèses. Si tu ne peux pas voir les images, fournis les mesures et les captures pour revue. Ne déclare aucune conformité visuelle sans inspection.

Pour un agent sans accès au dépôt, joindre les trois textes et les extraits autorisés nécessaires. Remplacer les éléments entre crochets. Un même agent peut effectuer les différentes passes. Si plusieurs agents interviennent, transmettre la même mission et les preuves de la dernière passe. Réserver la critique visuelle à un agent capable de lire les images ou à une personne.

## 1. Concevoir avant de coder

> Pour [rôle], l’objectif est [action] sur [écran]. Observe [écran voisin]. Décris deux dispositions possibles et choisis celle qui rend [information décisive] la plus facile à trouver. Indique le premier élément visible, les alignements, les styles réutilisés et ce qui change à 390 px. Critique ton choix avec un titre très long et un résultat vide. Rends le plan corrigé sans modifier le code.

## 2. Intégrer dans Django

> Améliore [route et zone] pour permettre [action]. Conserve l’en-tête et le menu de [rôle]. Retrouve le template, les composants JS et la feuille chargée. Réutilise les styles existants. Couvre chargement, données, vide, erreur et droits insuffisants selon le parcours. Vérifie au clavier et au pointeur, y compris après retour ou rechargement. Inspecte les deux formats, corrige et recapture.

## 3. Traduire une référence

> Reproduis [zone de la référence] dans [composant]. Relève dimensions, rythmes, bords communs, hiérarchie, variables et variantes visibles. Liste ce qui reste inconnu, notamment sur mobile. Conserve [éléments de l’application]. Compare le rendu à taille et contenu égaux. Corrige les deux ou trois écarts les plus gênants par passe. Joins les images et explique les écarts restants.

## 4. Adapter Flutter et vérifier la parité

> Pour [écran Flutter], prends [route Django] comme référence avec [rôle et données de test]. Vérifie ce qui est relié à l’API. Réutilise les widgets et le thème locaux. Teste largeur réduite, texte agrandi, clavier et retour. Compare côte à côte les deux implémentations sur ordinateur et mobile à chaque passe. Distingue différences de plateforme, fonctions manquantes et défauts visuels. Précise la cible exécutée.

## 5. Auditer sans modifier

> Sur [route], effectue [parcours] comme [rôle de test]. Pour chaque problème, indique état, taille, preuve, impact utilisateur, cause probable et correction minimale. Vérifie les libellés, le contraste, le focus, les zones tactiles et l’accès aux actions après défilement. Classe les obstacles au parcours avant les détails de finition. Ne modifie aucun fichier applicatif.

## 6. Corriger un défaut ciblé

> Reproduis [défaut] à [taille et état]. Capture avant, identifie la contrainte responsable, corrige la source et rejoue exactement le scénario. Vérifie aussi l’autre format et un écran voisin si le composant est partagé. Ne masque pas le débordement en coupant le contenu. Fournis les captures avant/après et les tests exécutés.

## Objets à transmettre entre les passes

Copier [mission.json](mission.json) et [revue.json](revue.json) dans le dossier local de la mission. Le premier est un exemple exécutable de connexion Expert. Adapter les champs au besoin. Le second accueille une observation par combinaison de surface, format, rôle et état. Utiliser `non_verifie`, `a_corriger` ou `valide`. Conserver les limites et les preuves des passes précédentes. Réserver `valide` aux critères effectivement contrôlés.

### Capturer l’état initial

Avec Django local sur le port 1111, Playwright Python et Chromium installés, lancer depuis la racine avec un nom de passe inédit.

```bash
mon_env/bin/python scripts/capture_design.py docs/design/mission.json connexion-01
```

Le script ouvre l’URL locale dans deux sessions vierges. Il attend le sélecteur CSS unique et visible de `repere`. Les dimensions sont en pixels CSS. Le format mobile simule la largeur du navigateur. Les PNG pleine page et `mesures.json` restent dans `reports/design/connexion-01/`. Ouvrir les deux images. Le code de sortie vaut 1 en présence d’alertes de capture, réseau, console ou débordement. Une redirection ou un repère absent empêche la capture concernée. Un résultat sans alerte laisse volontairement `inspection_visuelle` à faux dans les mesures brutes.

### Vérifier les interactions

Le script ne joue pas les champs descriptifs de la mission. Pour l’exemple, parcourir les champs avec Tab, contrôler le focus et tenter une soumission vide sur une instance de test. Consigner chaque résultat dans la revue. Pour une session authentifiée ou un écran Flutter rendu sur canvas, utiliser le scénario navigateur adapté ou un test de widgets avec captures. Pour la CTC, examiner `scripts/check_ctc_parity_browser.py` et ses prérequis avant exécution. Ne jamais inclure de secrets ou de données personnelles dans les objets ou les captures à partager.

## Serveurs MCP du projet

Ouvrir la racine du dépôt dans le client. Les profils sont dans `.codex/config.toml` (Codex), `.mcp.json` (Claude Code), `.cursor/mcp.json`, `.gemini/settings.json` et `.vscode/mcp.json`. Pour un client compatible avec le format JSON de Claude, reprendre la section `mcpServers` et résoudre les chemins depuis la racine. Aucun serveur global n’est requis.

Sur une nouvelle machine avec Node 24, npm et Google Chrome, installer les dépendances verrouillées puis recharger le client et vérifier les serveurs autorisés pour ce projet.

```bash
npm ci --prefix tools/design-mcp --ignore-scripts --no-audit --no-fund
codex mcp list
```

| Serveur | Quand l’utiliser | Limite |
|---|---|---|
| Playwright | Naviguer, interagir, inspecter la console et ouvrir les captures | Chrome isolé, sans la session personnelle. Utiliser un compte de test. |
| shadcn | Examiner une structure, ses variantes et ses états | Adapter le principe aux composants Django ou Flutter. Ne pas installer de code React par défaut. |
| Context7 | Vérifier l’API d’une bibliothèque publique et sa version | Envoyer une question générique sans code privé, identifiants ni données métier. |
| Figma | Lire le cadre, les variables et les ressources d’une maquette fournie | Connexion OAuth par utilisateur et par client. Limiter la lecture à la référence demandée. |

Pour connecter Figma dans Codex, exécuter `codex mcp login figma` et terminer l’autorisation dans le navigateur. Les autres clients gèrent leur propre connexion. Ne pas enregistrer de jetons dans ces fichiers partagés. L’absence de Figma ne bloque pas une revue sur captures. Si les outils MCP ne sont pas accessibles dans la session, le script Python de capture reste indépendant.
