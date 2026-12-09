# Réalisation et recette de la complétion — 26 novembre 2026

Les changements sont présents dans le dépôt local. Ce document décrit la réalisation ; le rapport d’audit initial reste un constat de la version antérieure. Aucune publication Git ni mise en production n’est attestée ici.

## Résultats de recette finale

- **144 tests réussis, aucun échec** : complétion et régressions GED, réception administrative, réunions et sauvegarde. Détail JUnit dans `../06_PREUVES/COMPLETION/RESULTATS_TESTS/recette_finale.xml` et log `completion_recette_finale.log` (57,11 s).
- Trois scénarios navigateur réussis séparément : finance/avis ISO/création et liste de réunions (dernier passage 74,01 s), communication (22,38 s), invitation et accès de l’invité (35,63 s).
- 64 captures après modification, ordinateur/téléphone et clair/sombre ; les versions initiales restent dans BASELINE. Les captures ont été effectivement inspectées et les écarts corrigés puis recapturés.
- Contrôles Django, Ruff et `git diff --check` réussis ; `makemigrations --check --dry-run` : aucune modification détectée.
- Cinq avertissements de la recette : dépréciation ReportLab et courte clé JWT des mocks LiveKit. Ils ne constituent pas un test du secret ou du service de production.

Le test PV initialement en échec a été corrigé sans modifier les droits : le coordonnateur non invité reçoit 404 ; après invitation explicite il reçoit 400 et le message « validateur officiel » attendu. La signature n’est jamais automatiquement autorisée.

## Résultats réalisés

| Lot | Réalisation | Preuve et limites |
|---|---|---|
| 1 — Permissions | Lecture interne des contributions protégée ; création publique limitée à la phase et aux dates d’enquête LEGACY ; auteur de modération dérivé de la session, motif et journal, contribution originale préservée. Validation légistique réservée au juriste effectivement assigné, à la bonne phase ; un drapeau CTC ne vaut pas ce droit. | `tests/test_completion_permissions.py`. Les habilitations institutionnelles Phoenix nouvelles ne sont pas créées. |
| 2 — Circuit | Service d’introduction commun aux deux boutons web et à l’API ; examens initialisés, ISO attribué au profil ACGT ; transmission atomique et vérification des avis actuels, du refus FEC et des retours ; méthode/science limitées à leur phase ; motivation obligatoire. | `apps/governance/ctc_workflow.py`, `tests/test_completion_workflow.py`. La reprise institutionnelle après renvoi et la décision finale restent à arbitrer. |
| 3 — Métier | Finance raccordée aux écritures réelles : saisie, versions, contrôle indépendant, historique et totaux confirmés par devise. Recherche des codes GED limitée au périmètre ; plusieurs versions d’un dossier ne deviennent pas des doublons de dossiers. Avis attribué accessible depuis la lecture de norme, références ISO, décision motivée et relecture ; historique des examens depuis les assignations. | API et navigateur : saisie de 125,50 USD par un GAF, confirmation par un autre responsable, total confirmé retrouvé ; avis ISO enregistré puis relu en base et dans l’écran. Ne constitue pas une recette de tous les profils ni une comptabilité générale complète. |
| 4 — Fonctions raccordables | Communication ST19 raccordée aux envois SC/GT existants : cibles confirmées, message, pièce ou document accessible, historique et détail. Suivis de dépôt interne, e-mail et lecture séparés. Sauvegarde SQLite durcie : vérifications explicites, toutes les tables, fichiers privés, contrôle temporaire nettoyé et modes privés ; message borné à l’intégrité de copie. | Quatre tests communication et dix tests supplémentaires de sauvegarde ; envoi réel dans la base fictive depuis le navigateur, aucun e-mail externe. Pas de prétention à une restauration applicative ou PostgreSQL certifiée. |
| 5 — Recette | Tests ciblés et régressions, contrôle Django, Ruff, absence de migration manquante, captures avant/après et corrections observées. | Voir `../06_PREUVES/COMPLETION/`. La suite entière, la production, Flutter et les 19 profils en navigateur ne sont pas certifiés par cette recette. |
| 6 — Réunions | Création planifiée ou immédiate, organisateur invité automatiquement, confirmation et accès à la bonne salle ; invitation via candidats autorisés ; invité capable d’ouvrir sa convocation et la salle ; heure d’ouverture pour une séance future ; sortie de salle distincte de la clôture métier. | Trois recettes navigateur (finance/avis/création, communication, invitations) et tests réunions. LiveKit désactivé en recette : l’indisponibilité est effectivement affichée ; aucun succès audio/vidéo réel n’est revendiqué. |

## Vérification visuelle

Avant : captures dans `BASELINE/` (finance, coordination, communication, réunions et lecteur ISO).
Après : captures ordinateur 1440×1000 et téléphone 390×844, clair/sombre, dans `APRES/`.

Les écarts observés ont déclenché une correction puis une nouvelle visualisation : marges du module financier sur téléphone ; contraste des convocations et de la note du formulaire en sombre ; défilement du formulaire sous l’en-tête fixe. L’image de contraste avant correction est conservée dans `ECARTS_CORRIGES/`. Les nouvelles convocations ont été personnellement relues après correction.

Les manifestes détaillent les pages effectivement capturées et le contrôle de débordement horizontal. Les parcours exécutent de vrais POST sur un serveur Django de test et contrôlent leurs résultats ; la capture d’un formulaire seule n’est pas comptée comme opération métier vérifiée.

## Isolation et données

Base pytest et fichiers temporaires distincts, identités et dossiers fictifs ; paramètres de test sans SMTP, FCM, Twilio, Drive ni service vidéo réel. Le garde réseau refuse les connexions externes des tests Python et le navigateur ne charge que le serveur de recette et les fichiers statiques locaux. Les notifications internes de test peuvent être créées en base ; elles n’attestent aucun envoi à un utilisateur réel.

Les migrations existantes avaient été appliquées séparément avant cette réalisation. Les changements courants n’ajoutent pas de modèle ni de champ ; `makemigrations --check --dry-run` ne détecte aucune migration à générer.

## Ce qui reste hors validation

- Arbitrages existants : matrice 19 sous-rôles historiques / 19 postes ST v3 / 24 postes Phoenix, suppléances, reprise après renvoi, consolidation et décision finale, contrôle des pièces institutionnelles, applicabilité et clôture SIG.
- Modules nouveaux sans périmètre arrêté : comptes/habilitations, relations usagers, publication institutionnelle, SIG complet, comptabilité générale, matrices et calculs normatifs. Le raccordement de la communication ne termine pas ces autres modules.
- Test de connexion LiveKit réelle à plusieurs participants, permissions caméra/micro sur appareils et reconnexion réseau ; configuration du service et environnement dédiés nécessaires.
- Restauration applicative complète, PostgreSQL, rétention et copie distante, objectifs RTO/RPO ; le succès d’une copie SQLite n’en constitue pas la preuve.
- Recette Flutter séparée et contrôle après déploiement.

Le verdict global de disponibilité institutionnelle reste donc réservé. Les opérations décrites ci-dessus sont implémentées et leurs preuves sont individualisées ; elles ne rendent pas automatiquement toute la plateforme prête.
