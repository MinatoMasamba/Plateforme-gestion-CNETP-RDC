# Recette du poste 6 — administration du Secrétariat technique

> État historique : les règles de confirmation du GT décrites dans cette recette ont été remplacées sur instruction utilisateur. Le GT ne possède plus de statut ; voir [la modification et la nouvelle recette](../gt_sans_statut/RAPPORT.md). Les captures et résultats antérieurs sont conservés.

## Périmètre et résultat

Implémentation sur les templates Django existants, sans React. Le compte local `superuser` (`sourceacademique@gmail.com`) conserve son mandat ST-V3-06 et ses attributs d’administration. Le titulaire nominal Pius NGOIE ONOMBA n’est pas remplacé dans la matrice.

Le parcours de réception administrative d’une transmission historique existante fonctionne dans le navigateur : brouillon, pièces privées, enregistrement, accusé PDF, registre, notification interne et audit. Les essais métier créant des dossiers ont été exécutés sur une copie SQLite isolée. Les captures contiennent des données de recette, sans valeur officielle.

| Parcours | Résultat | Preuve et limite |
|---|---|---|
| Réception conforme sans rapport de SC | PASS sur périmètre testé | Desktop 1440×1000, tablette 820×1180, mobile 390×844 ; POST 200, accusé PDF 200, notification interne et 5 événements d’audit par réception |
| Vote insuffisant, date future, pièce manquante ou PDF invalide | PASS côté backend | Tests ciblés ; aucune réception officielle créée |
| GT proposé | PASS côté backend | Brouillon autorisé, enregistrement refusé tant que le GT n’est pas confirmé |
| Rapport de SC reçu ultérieurement | PASS côté backend | Pièce privée, mise à jour du processus existant et conservation de l’accusé initial |
| Double enregistrement | PASS côté backend | Même référence et un seul événement d’enregistrement |
| Accès tiers aux pièces | PASS côté backend | Refus d’accès testé ; aucune URL publique des fichiers |
| Registre et compteurs après réception | PASS sur périmètre testé | Rechargement après confirmation serveur ; compteurs et file recalculés |
| Brouillon puis soumission de PV | PARTIEL | Deux versions conservées et version soumise figée ; approbation officielle désactivée faute de validateur défini |
| Signature du PV par ancienne API | PASS côté backend | Poste 6 refusé ; PV administratifs versionnés non signables tant que le circuit de validation n’est pas défini |
| Régénération du PV par ancienne API | PASS côté backend | Refus 409 pour préserver la rédaction versionnée |
| Demandes d’accès et de revue | PARCOURS EXISTANT | Raccourci vers le module existant ; aucune nouvelle recette navigateur complète des demandes dans ce lot |
| Transmission de l’accusé par courriel, livraison, reprise sur échec | NON IMPLÉMENTÉ dans le nouveau registre | Notification interne enregistrée ; elle ne prouve ni envoi courriel ni lecture |
| Création d’une norme nouvelle avec référence provisoire | NON IMPLÉMENTÉ dans ce formulaire | Sélection d’une transmission historique existante uniquement |
| Rectification administrative | PARTIEL | Événement supplémentaire conservé ; l’accusé original reste inchangé, pas de document rectificatif complet |
| PV → décisions structurées → tâches → validation → diffusion | PARTIEL / BLOQUÉ PAR DÉCISION MÉTIER | Décisions textuelles conservées ; responsables et échéances ne sont pas encore des champs structurés du formulaire ; validateur officiel à définir |
| Circuit complet des 19 postes | NON RECETTÉ dans ce lot | Ce travail ne constitue pas une validation globale des cinq espaces |

## Conditions métier conservées

Réception administrative, indexation et validation d’entrée sont distinctes. Le poste 6 ne valide pas la norme. Le rapport de revue absent laisse l’indexation et l’examen soumis aux conditions du moteur existant. Aucun circuit Phoenix n’est migré vers le moteur historique.

L’expéditeur doit avoir un mandat officiel en cours dans la SC ; une simple adhésion ne vaut pas autorisation. Le groupe doit appartenir à la SC et être confirmé pour enregistrer officiellement la réception. Le rapprochement automatique entre le rattachement historique de la norme et la SC déclarée n’est pas implémenté : l’agent contrôle l’origine explicitement.

PDF, PNG et JPG sont contrôlés côté serveur, avec une limite conservatoire de 10 Mio par pièce et contrôle réel du fichier. Cette extension de la limite GED au formulaire de réception reste un choix technique, à ne pas présenter comme une nouvelle règle officielle. La lisibilité métier du contenu reste vérifiée par l’agent.

Le 1er novembre 2026, les 30 GT des tomes 0 à 3, 5 et 6 ont été confirmés dans la base locale sur instruction explicite de l’utilisateur. Les cinq GT du tome 4 restent proposés. Voir `../confirmation_gt/CONFIRMATION_30_GT.md` et les événements associés. Aucun mandat n’a été créé par cette confirmation.

## Vérifications

- Régression ciblée : **74 tests réussis**, trois avertissements de dépendances ; `regression.log`.
- Vérification Django : aucun problème ; `django-check.log`.
- Ruff sur les modules concernés : aucune erreur ; `ruff.log`.
- Syntaxe JavaScript contrôlée avec `node --check`.
- Migrations additives 0041 à 0043 appliquées ; absence de nouvelle migration manquante contrôlée.
- Parcours Playwright et vérifications ORM : `parcours_navigateur.json`, `navigateur.log`.
- Aucun débordement horizontal ni erreur JavaScript relevé dans les trois formats testés.
- Captures visualisées ; accusé PDF rendu et contrôlé visuellement.

## Captures et design

Avant : `../reception_superuser/serveur_8001_desktop_avant.png` et `../reception_superuser/serveur_8001_mobile_avant.png` (état antérieur conservé).

Après : `formulaire_desktop.png`, `formulaire_tablet.png`, `formulaire_mobile.png`, `resultat_desktop.png`, `resultat_tablet.png`, `resultat_mobile.png`, `activite_desktop.png`, `activite_tablet.png`, `activite_mobile.png`, `pv_soumis_desktop.png`.

Composants et principes : `DESIGN_SYSTEM.md`. Templates Django, CSS, JavaScript, Lucide et Playwright réellement utilisés. Aucun usage externe de Figma, Penpot, v0 ou Framer revendiqué.

## Points restant à arbitrer

Le validateur des PV par catégorie de réunion, le positionnement exact de la validation d’entrée par rapport à l’indexation, les destinataires de certains rapports et les conditions financières des présences ne sont pas inventés. Le statut global du périmètre administratif complet reste **PARTIEL**, malgré le succès du parcours de réception testé.

## Incident du serveur local corrigé

Après collectstatic, WhiteNoise gardait l’ancienne longueur du fichier JavaScript dans le processus déjà lancé (10 976 octets annoncés contre 11 345 réels). Le navigateur recevait un script tronqué et signalait une erreur de syntaxe. Le processus local a été rechargé, le fichier servi a été contrôlé avec `node --check`, et la version de l’URL du script a été changée pour écarter les anciens caches du navigateur. Les sources statiques n’ont pas été modifiées dans staticfiles.
