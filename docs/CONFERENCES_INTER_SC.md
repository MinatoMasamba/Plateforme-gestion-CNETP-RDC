# Conférences inter-SC

Les conférences de communication avec toutes les sous-commissions se créent depuis
`/dashboard/administration/conferences/`. Elles conservent une `Reunion` de type
`ASSEMBLEE` et de mode `SALLE`, avec les présences et enregistrements existants.
Les autres réunions gardent leur parcours habituel.

## Accès

L'accès à la console et les permissions `meetings.view_reunion`,
`meetings.add_reunion` et `meetings.add_conference` sont nécessaires à la création.
Le créateur est modérateur. Les invitations et les rôles sont choisis explicitement
par compte : aucune appartenance à une SC ne donne automatiquement accès.
Les observateurs peuvent avoir un compte sans profil Expert ; leur connexion passe
par `/se-connecter-user/`. Ils ne peuvent ni publier un flux, ni écrire, ni lever
la main. Les jetons média reproduisent ces restrictions côté serveur.

Le centre permanent est `/conferences/`. Les liens d'accès, admissions, messages,
demandes de parole et choix de source sont persistés. Une source téléphone est
limitée au compte organisateur qui l'a créée et expire au bout de huit heures.

## Mise en service

- Appliquer la migration `meetings.0009_conference_inter_sc` et collecter les statiques.
- Utiliser les paramètres LiveKit déjà existants : URL, clé et secret serveur.
- Configurer le webhook LiveKit signé existant pour les présences réelles.
- Pour une captation, déployer LiveKit Egress et définir `LIVEKIT_EGRESS_OUTPUT_DIR`
  sur un répertoire privé partagé entre Egress et Django. Ne pas utiliser le dossier
  public `media/`. Ce paramètre est vide par défaut : la captation reste désactivée.
- Le modérateur doit avoir `meetings.add_enregistrement` ; l'annonce de captation
  doit avoir été sélectionnée lors de la création.
- Caméra, microphone et partage d'écran nécessitent HTTPS hors localhost.

La fermeture de la conférence déconnecte la salle média. Le webhook d'enregistrement
confirme la fin du fichier ; aucun succès média n'est simulé par l'interface.
Les invitations sont enregistrées sans envoi automatique d'e-mail.

## Vérification

Tests ciblés : `tests/test_conference_inter_sc.py`, complétés par les tests des salles
historiques. Les contrôles des jetons, permissions et vues ne remplacent pas un essai
média entre deux appareils (audio, vidéo, écran, téléphone et captation).

## Documents de séance

Le formulaire accepte des liens http(s) et jusqu’à dix fichiers PDF, DOCX, XLSX,
PPTX ou TXT, de 10 Mo maximum chacun. Les imports utilisent le répertoire privé
`.conference_documents/`, personnalisable par `CONFERENCE_DOCUMENT_ROOT` dans les
réglages Django. Inclure ce répertoire dans les sauvegardes et le conserver lors
des déploiements. Les téléchargements exigent une invitation active avec un rôle
Expert ou Modérateur ; les observateurs n’accèdent pas aux pièces.
