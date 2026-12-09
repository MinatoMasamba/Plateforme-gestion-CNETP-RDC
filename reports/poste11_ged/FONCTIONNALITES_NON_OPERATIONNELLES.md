# Limites et décisions restant nécessaires

## Données réelles de ce poste

Le compte `superuser` est affecté au poste 11. Le mandat précédent du poste 6 a été terminé et conservé. Les titulaires nominaux de la matrice n’ont pas été remplacés.

Au contrôle du serveur local, sa file comporte **zéro dossier reçu admissible** et les quatre indicateurs sont à zéro. Le processus historique présent dans la base n’a pas de réception enregistrée ni de rapport de revue attaché. Le changement de poste du compte ne fabrique ni réception, ni vote, ni pièce. Le poste 6 doit d’abord recevoir un dossier réel et son rapport ; le chef du pôle 2 doit renseigner un code autorisé.

## Référentiel de codification

Une nomenclature globale de formatage automatique des codes n’a pas été trouvée dans les sources examinées. Aucun format tel que `NCD-IT-101` n’a donc été inventé ou activé. L’implémentation utilise un catalogue de **codes explicitement autorisés par le chef du pôle 2**, rattachés à une norme, une SC et une référence officielle. Le poste 11 sélectionne un code existant ; il ne s’en attribue pas librement un.

Le contrôle automatique du format d’une future nomenclature officielle reste à définir à partir de cette nomenclature. Le contrôle humain de conformité à la source accompagne l’autorisation de chaque code.

## Archives historiques et formats

- Les anciennes réceptions ne possédant qu’une référence textuelle de rapport restent consultables ; elles ne suffisent plus à une nouvelle indexation. Le rattachement contrôlé de leurs pièces manquantes nécessite une réception administrative et ses justificatifs, sans effacer l’ancien historique.
- Les fichiers GED nouveaux restent privés. Les anciens fichiers publics déjà présents dans `NormeVersion.document` ne sont pas déplacés automatiquement par ce lot.
- La comparaison affiche les empreintes, les métadonnées et le texte extrait des PDF. Pas d’OCR ni de comparaison visuelle automatisée des images/scans ; les fichiers restent téléchargeables pour le contrôle humain.
- Une restauration crée une nouvelle version documentaire à confirmer ; elle ne restaure pas automatiquement le statut officiel d’une norme.
- La liste interactive présente au maximum les 250 dossiers les plus récents du périmètre et indique la limite lorsqu’elle est atteinte. L’activité affiche les 150 derniers événements autorisés.

## Autres espaces et clients

Les captures des 19 tableaux de bord vérifient le rendu et un refus d’accès à un module interdit. Elles ne valent pas recette complète des missions des 19 postes. Les modules encore annoncés « à développer » dans le dépôt restent des fonctions non opérationnelles ; les audits fonctionnels antérieurs conservent leur portée et leurs réserves.

Les validations finales des normes, certains circuits de rapports institutionnels, l’éditeur complet de formation, la diffusion/relecture des communications et les opérations de restauration système ne sont pas déclarés terminés par ce lot GED. La validation officielle de certains PV reste subordonnée à la désignation de leur validateur.

L’interface Flutter du nouvel espace GED n’a pas été implémentée ou recettée ici. Le lot porte sur le web Django et ses API.

Aucune sauvegarde/restauration de la plateforme, livraison de courriel ou validation institutionnelle réelle n’est déduite des notifications internes du jeu de recette.

## Écrans encore annoncés comme non opérationnels dans le shell CTC

Constat dans `templates/ctc/app/app.html` :

| Écran | Postes concernés | Limite visible |
|---|---|---|
| `planning` | 8 | Plan de travail encore présenté comme un lot à développer |
| `deliverables` | 8, 9 | Suivi détaillé des livrables non raccordé dans cet écran |
| `alerts` | 9 | Relances et alertes dédiées encore annoncées à développer |
| `exams` | 8 | Affectation des examens non raccordée dans cet écran |
| `contributions` | 13–16 | Calcul des jetons provisoire, règle officielle nécessaire |
| `expenses` | 15, 16 | Écran dédié non raccordé, distinct du registre financier existant |
| `statements` | 13, 14 | Écran de soumission/confirmation encore annoncé à développer |
| `accounts` | 17, 18 | Écran métier dédié aux comptes non raccordé |
| `backups` | 17, 18 | Registre de sauvegardes, restauration et incidents encore annoncé à développer |
| `training` | 17 | Sessions, présences et évaluations non raccordées dans cet écran |
| `communication` | 17, 19 | Relecture et publication des communications non raccordées dans cet écran |
| `usagers` | 17, 19 | Traitement des demandes d’usagers non raccordé |

Ce tableau décrit les écrans identifiés ; il ne déclare pas absents tous les services, registres ou interfaces d’administration qui pourraient traiter une partie du travail ailleurs dans le dépôt. Il faut les raccorder et les recetter avant de déclarer ces parcours opérationnels.

## Intitulés historiques à harmoniser

Le catalogue conserve certains codes de référence anciens, notamment `SC-VRD` pour le tome 4, alors que la matrice v3 retient `SC-ETR`. Les anciens identifiants et groupes n’ont pas été renommés ou réaffectés implicitement dans ce lot. La concordance et la définition des groupes du tome 4 doivent être traitées avec leur source officielle. Le retrait du statut des GT reste appliqué ; aucune nouvelle confirmation de GT n’est exigée par la GED.
