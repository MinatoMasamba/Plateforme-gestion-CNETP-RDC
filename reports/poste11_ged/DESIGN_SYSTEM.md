# CNE-ITP | GED et indexation documentaire

## Référence et périmètre

Référence : spécification fonctionnelle et direction artistique fournies dans la conversation. Stack conservée : templates Django, CSS, JavaScript, Tailwind local et Lucide. Validation par Playwright. Aucun framework React ajouté ; aucun usage de Figma, Penpot, v0, Uizard, Framer, Mobbin ou Storybook revendiqué.

Le composant `templates/ctc/app/components/ged_workspace.html` est réutilisé par le gestionnaire GED et le chef du pôle 2. Les capacités viennent du poste actif : les fonctions de confirmation et d’autorisation des codes restent réservées au chef. Le déplacement du même composant entre modules conserve la fiche et évite plusieurs formulaires divergents.

## Composants et règles

| Composant | Fonction | Comportement |
|---|---|---|
| `ged-heading` | Identité, mission et actualisation | Poste affiché depuis le mandat ; hiérarchie sobre |
| `ged-kpis` | À indexer, bloqués, indexés, versions courantes à confirmer | Chiffres Django ; chaque carte ouvre la file filtrée |
| `ged-tabs` | Accès aux sept outils documentaires | Adaptation mobile, défilement local horizontal |
| `ged-queue-row` | Dossier, origine, rapport et état | Sélection visible ; recherche sur référence, code, tome et état |
| `ged-index-panel` | Contrôle du rapport, code, source et version | Dossier sélectionné ; indexation désactivée tant que les conditions ne sont pas réunies |
| `ged-source` | Fichier préparé et dépôt | PDF/PNG/JPG privés ; contrôle réel serveur ; 10 Mio maximum |
| `ged-feedback` | Erreur ou résultat confirmé | Région `role=status`, texte conservé et lisible |
| `ged-document` | Document, décision, version ou activité | Liens privés, auteur et date ; données persistantes |
| `ged-diff` | Comparaison | Métadonnées et texte extrait ; pas de texte fabriqué pour les scans |
| `ged-charts` | Volume, tomes et délais | Six semaines, dossiers distincts par tome, délais fondés sur les dates disponibles |

Les états documentaires sont exprimés par un texte et une couleur. Les versions retournées à correction restent dans les dossiers à reprendre. Seule la dernière version de chaque dossier alimente le compteur « Versions à confirmer » ; les anciennes décisions restent consultables.

## Couleurs et lisibilité

Palette institutionnelle conservée : bleu `#0095c9`, jaune `#fff24b`, rouge `#db3832`. Les couleurs plus foncées servent au texte et aux boutons pour améliorer la lecture : texte bleu `#006f98`, bouton principal `#007aa3`, texte principal `#17334b`, texte secondaire `#566d80`.

Rapports de contraste calculés sur blanc : bouton principal avec texte blanc **4,87:1**, texte bleu **5,63:1**, texte secondaire **5,39:1**. Le bleu initial du bouton donnait 3,96:1 et a été corrigé. Ces mesures portent sur les tokens cités, sans prétendre certifier toutes les interfaces de la plateforme.

Surfaces blanches légèrement translucides, bordures fines et ombres discrètes ; flou limité à 5 px. Le thème sombre possède ses propres tokens de texte, surface et bordure. Les champs gardent un fond lisible.

## Responsive et interactions

- Desktop : file et fiche côte à côte ; quatre cartes KPI ; trois graphiques.
- Tablette : cartes en deux colonnes et fiche sous la file quand l’espace manque.
- Mobile : marges latérales, champs sur une colonne, boutons tactiles et onglets à défilement local ; aucun défilement horizontal du document.
- Survol et apparition légers ; `prefers-reduced-motion` respecté.
- Pas de confirmation pendant un dépôt ou une actualisation : l’ancienne source ne peut pas être utilisée par un clic rapide.
- Focus visible, champs étiquetés, cases explicites et messages accessibles.

## Modèle réutilisable et Template Creator

Nom retenu : **CNE-ITP | GED et indexation documentaire**. Le modèle réutilisable est constitué des templates, styles et interactions du dépôt, branchés aux services Django.

Le skill Template Creator a été consulté. Il impose « Require exactly one supported reference » et n’accepte pas un template Django comme projet Sites. Aucun modèle installable dans la galerie n’est annoncé. La spécification fournie et les composants du dépôt restent les références de réutilisation.
