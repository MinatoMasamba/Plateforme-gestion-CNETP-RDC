# AUDIT 14 — Communicateur (`communicateur`)

Audit indépendant du 23/11/2026, révision e610a29d. Inspection en lecture seule ; aucun test autonome, navigateur ni envoi exécuté par cet auditeur. Les tests cités sont **CODE / NON TESTÉ** tant que le directeur n'en apporte pas un résultat précis. Un gabarit lu n'est pas une preuve VISIBLE. Ce rapport remplace les affirmations non attestées de l'extrait initial.

## 1. Identification

- Mission 14, sous-rôle historique `communicateur` issu de `COMMUNICATOR` : `web/ctc_views.py:71`. Famille historique Logistique : `web/ctc_views.py:91`.
- Poste nominatif ST v3 19, « Chargé de communication et relations usagers », pôle ST-P4 : `apps/governance/st_matrix.py:35`. Il ne faut pas assimiler 19 sous-rôles historiques, 19 postes nominatifs ST v3 et 24 postes Phoenix.
- Modules étudiés : `apps/governance/st_spaces.py`, shell CTC, `api/v1/messaging/dispatch_views.py`, `apps/messaging/dispatch_services.py`, `dispatch_models.py`, messagerie directe, catalogue et droits de reporting, annonces App Store et contrôle console.
- Périmètre des observations : code de navigation et services ; réception SMTP, lecture réelle, publication publique et comportement mobile **NON TESTÉ**.

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, G14 p.39, décrit la préparation d'une information dont la diffusion a été autorisée : contrôler version, auteur, destinataires, canal, données personnelles et accord ; remettre le projet au valideur désigné puis aux destinataires autorisés ; conserver message validé et résultat d'envoi vérifié. Le registre est attendu **lorsque le service est disponible**. Le guide interdit de confondre projet de norme et norme publiée, ou envoyé, reçu et lu.

Le produit annonce en complément « Préparer les publications et traiter les demandes des usagers » (`st_spaces.py:238`) et un futur circuit de relecture/publication (`templates/ctc/app/app.html:211`). Ces annonces ne constituent pas une habilitation actuelle à publier une annonce publique ni à diffuser sans validation.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve |
|---|---|
| Menu ST19 : tableau de bord P4, Communication, Relations usagers, Mes réunions | **CODE**, `st_spaces.py:182-185`. Contrat d'isolation déclaré dans `tests/test_st_space_isolation.py:33-44` ; **NON TESTÉ** par cet auditeur. |
| Communication et Relations usagers annoncés mais non raccordés | **INDISPONIBLE** dans le shell étudié : `app.html:210-214` inclut `space_module_placeholder.html:2-12`, qui affiche explicitement « Module à venir ». Ce constat est statique, pas VISIBLE. |
| API réelle d'envoi institutionnel SC/GT | **CODE**, `api/v1/messaging/dispatch_views.py:55-113` ; création par `send_dispatch`, liste/cibles/détail. Ce n'est pas une fonctionnalité fictive. |
| Expéditeur confirmé et destinataires compatibles | **CODE**, `dispatch_services.py:32-65` : mandat ST actif via `actor_mandate` (`st_operations.py:20-27`), cible SC/GT de la version courante, SC validée/active, destinataires actifs et mandats/affectations confirmés. Une appartenance historique CTC seule ne suffit pas. |
| Validation de texte/pièce, idempotence et gel | **CODE**, `dispatch_services.py:68-104,128-154` : formats/signatures, 10 Mo, objet et contenu, UUID/empreinte, refus cible vide, verrou plateforme. |
| Registre d'envoi, mandat, destinataires, fichiers privés | **CODE**, `dispatch_services.py:155-189`, `dispatch_models.py:34-91`. Envoi immuable au niveau des méthodes modèle ; journal `ST_DISPATCH` avec mandat. |
| Résultat d'envoi distinct de la lecture | **CODE**, `dispatch_models.py:82-88` distingue statut SMTP « accepté par le serveur e-mail », notification interne reçue et `read_at` ; `dispatch_views.py:129-141` ne permet qu'au destinataire d'accuser lecture pour lui-même. Aucune réception humaine effective n'est déduite. |
| Interface de suivi dans les rapports ST | **CODE**, `reports_module.html:89-94,129-137`. ST19 n'a pas la vue `rapports` dans `allowed_views_for_post` (`st_spaces.py:200-216`), contrairement aux postes 6,10,11. |
| Messagerie directe réelle | **CODE**, `api/v1/messaging/views.py:16-39,53-109,113-129` : échanges personnels, appartenance CTM partagée pour un destinataire, contacts filtrés. Pas de droit automatique interinstitutionnel déduit du rôle communicateur. |
| Notifications personnelles | **CODE**, `st_notifications.py:51-58` lit les notifications réelles ; les cas documentaires supplémentaires ciblent seulement ST10/11 (`:14-21`). Leur absence pour ST19 ne signifie pas centre toujours vide. |
| Annonces publiques App Store | **CODE**, `apps/appstore/services.py:94-95` réserve la gestion à `has_console_access` (`apps/dashboard/console_permissions.py:28-33`). Le rôle communicateur seul n'accorde pas ce droit. |
| Communiqués et reporting distincts | **CODE**, `apps/messaging/official_dispatch.py:38-54` archive un communiqué issu d'un actif officiel ; `apps/reporting/catalog.py:61` propose P8 « Communication et séances ». L'habilitation de rapport est explicite, datée et liée au type (`apps/reporting/services.py:24-58`). Aucun accès effectif n'est présumé. |

## 4. Fonctionnalités manquantes

| Besoin et source | Attendu | Actuel / preuve | Conséquence |
|---|---|---|---|
| Préparer et soumettre un message au valideur ; Guide G14 p.39 et annonce `app.html:211` | Parcours compréhensible projet → accord → diffusion autorisée | Écran `communication` **INDISPONIBLE** ; l'API de dispatch envoie directement et son modèle ne porte pas de statut de relecture/approbation (`dispatch_models.py:34-55`). | Le titulaire doit utiliser une validation hors du module ou un autre circuit effectivement habilité ; aucun contrôle d'accord par le module de communication n'est démontré. |
| Consulter son registre et ses résultats ; G14 p.39 conditionne ce besoin au service disponible | Liste personnelle et distinction envoyé/SMTP/lu | Registre réel côté API mais raccord UI retrouvé seulement dans rapports ; ST19 n'a pas cette vue (`reports_module.html:89-94`, `st_spaces.py:209-215`). | Brique existante difficile à utiliser depuis le poste dédié. Ce n'est pas une absence de registre dans toute la plateforme. |
| Traiter les demandes d'usagers ; annonce `st_spaces.py:238` | Boîte avec réception, suivi et réponse | `usagers` reste un placeholder (`app.html:213-214`). Les demandes CTC et messages directs ne sont pas démontrés comme sa boîte métier. | Fonction annoncée **INDISPONIBLE** dans le périmètre étudié ; pratique quotidienne externe. |
| Publication publique, campagnes, notifications ciblées autonomes | Périmètre et valideur à définir | Aucune habilitation spécifique dans `mandate_capabilities` (`st_matrix.py:79-93`) ; annonces App Store sous console. | **À ARBITRER** : évolution, pas bug d'accès avéré. Ne pas ouvrir ces droits par déduction du titre. |

## 5. Problèmes d'interface

- **CODE** : deux entrées professionnelles ST19 aboutissent à « Module à venir », avec un retour au tableau de bord et un lien audit (`space_module_placeholder.html:5-12`). L'indisponibilité est honnêtement signalée ; aucune fausse donnée n'y est affichée.
- **CODE** : le suivi des envois existe dans `reports_module.html:89-94` mais n'est pas raccordé à la vue `communication`. Aucun formulaire autonome appelant la création `/api/v1/communications/` n'a été retrouvé dans le shell CTC ; les appels retrouvés concernent cibles/suivi des rapports.
- **NON TESTÉ** : lisibilité, contraste, clavier, responsive, performances et existence de raccourcis visibles. Aucun défaut visuel n'est déclaré sur simple lecture.
- Les interfaces de messagerie ou App Store situées ailleurs ne sont pas supposées accessibles ou adaptées au mandat ST19 sans essai et droit explicite.

## 6. Bugs et incohérences

| ID | Module, comportement et reproduction proposée | Preuve | Gravité / confiance |
|---|---|---|---|
| A14-01 | Rupture entre droit API et navigation ST19. Avec un mandat ST19 confirmé, ouvrir Communication puis rechercher création/suivi d'un envoi SC/GT. La capacité existe au serveur mais le module métier reste vide ; rapports n'est pas dans les vues autorisées. Parcours **NON TESTÉ**. | `dispatch_services.py:32-36`, `app.html:211`, `st_spaces.py:200-216`, `reports_module.html:89-94,136`. | **P2**, élevé sur CODE ; impact UI à vérifier. |
| A14-02 | Accord de diffusion non porté par le dispatch générique : un envoi a un mandat et un auteur, mais pas d'approbation/valideur attaché. Préparer un envoi sans preuve d'accord et vérifier le contrôle attendu par G14. **NON TESTÉ** ; ne pas envoyer réellement. | Guide G14 p.39 ; `dispatch_models.py:34-55`, `dispatch_services.py:128-189`. | **À ARBITRER**, confiance élevé sur absence du champ, moyen sur exigence de contrôle logiciel (validation externe possible). |

Ne sont **pas** retenus comme bugs : classement historique Logistique contre ST-P4 v3 (référentiels différents) ; refus de publication App Store au rôle seul (droit console légitime) ; droit de dispatch partagé entre mandats ST (politique explicite existante, pas escalade démontrée) ; absence de cas documentaires ST19 (les notifications personnelles restent disponibles). Aucun P0/P1 de sécurité démontré par cet auditeur.

## 7. Permissions

- L'accès aux modules ST v3 est contrôlé au serveur pour une vue demandée (`web/ctc_views.py:949-955`) et les gabarits sont conditionnés par `st_allowed_views` (`app.html:210-214`). Refuser `accounts` au ST19 est une interdiction légitime (`test_st_space_isolation.py:37-44`, **CODE / NON TESTÉ**).
- Dispatch : `IsAuthenticated` en entrée (`dispatch_views.py:55-57`), mandat actif et poste confirmé par service, gel, cible et destinataires vérifiés ; pas d'autorisation fondée sur le simple nom d'une structure. L'API est donc utilisable par un titulaire ST19 confirmé, mais pas nécessairement par son homologue historique sans mandat.
- Lecture des dispatchs : émetteur/destinataire, ou agent staff avec permission spécifique (`dispatch_services.py:107-113`) ; pièce servie après ce même filtrage, `private, no-store` (`dispatch_views.py:115-127`). L'accusé de lecture ne peut être posé au nom d'autrui (`:129-141`).
- Publication App Store : groupe console/superuser. Reporting institutionnel P8 : mandat et habilitation de rapport en vigueur ; la présence de ce modèle ne garantit pas le droit du communicateur (`reporting/services.py:24-58`).
- Messagerie directe : périmètre CTM partagé, distinct de l'envoi institutionnel SC/GT. La restriction n'est pas considérée comme défaut avant arbitrage du périmètre de communication.

## 8. Expérience utilisateur

Le rôle est identifiable et possède une navigation spécialisée, mais ses deux écrans métier centraux restent annoncés à venir. Des briques utiles de communication sont réellement implémentées ailleurs : envoi institutionnel, journal et résultats, messagerie, notifications, rapports et annonces. L'absence d'assemblage en parcours dédié empêche de conclure à un outil quotidien vérifié pour ce poste. Le guide prévoit précisément de préparer sans envoyer dans l'exercice ; ce contrôle a été respecté.

| Cas professionnel | Constat / résultat attendu | Qualification |
|---|---|---|
| Normal | Mandat ST19 actif, message autorisé et cible confirmée : service permet envoi, archive et suivi. Parcours UI dédié non disponible. | **CODE / NON TESTÉ** |
| Incomplet | Objet vide, ni texte ni pièce, cible vide/double ou aucun destinataire confirmé : ValidationError avant envoi. | **CODE / NON TESTÉ**, `dispatch_services.py:130-154`. |
| Interdit | Adhésion CTC seule, mandat inactif ou publication App Store sans accès console : refus légitime. | **CODE / NON TESTÉ**, `st_operations.py:20-27`, `appstore/services.py:94-95`. |
| Erreur plausible | Réemploi du même UUID avec contenu différent : conflit ; pièce falsifiée ou excessive : refus. | **CODE / NON TESTÉ**, `dispatch_services.py:68-104,145-150`. |
| Retour/correction | Envoi conservé, non modifiable ; une correction est un nouvel envoi. Relance email et accusé de lecture existent à l'API, mais circuit de retour du valideur non raccordé dans Communication. | **CODE / NON TESTÉ**, `dispatch_models.py:68-74`, `dispatch_views.py:129-147`. |

## 9. Recommandations

1. Définir le valideur et la preuve d'accord pour chaque famille de message ; ne pas attribuer automatiquement un droit de publication au rôle.
2. Raccorder la vue Communication aux briques de dispatch existantes : destinataires confirmés, prévisualisation, pièce, accord de diffusion, envoi et registre personnel. Conserver la distinction notification interne, SMTP accepté et lecture attestée.
3. Réutiliser un circuit de rapport habilité lorsque adapté, en expliquant son accès ; ne pas confondre rapports ST simples et reporting institutionnel à habilitations.
4. Définir le minimum métier de Relations usagers avant implémentation (source des demandes, responsable, délais, réponse et archivage). Maintenir un état d'indisponibilité explicite en attendant.
5. Faire contre-tester sur instance isolée : ST19 envoi valide ; mandat expiré/absence ; cible vide ; pièce invalide ; UUID réutilisé ; lecture d'autrui refusée ; précision des statuts d'envoi ; accessibilité et mobile. Tests existants pertinents : `tests/test_institutional_dispatch.py`, `test_st_space_isolation.py`, `test_st_notifications.py` ; leur simple existence n'est pas une preuve d'exécution.

## 10. Verdict individuel

**Partiellement fonctionnel.** Les briques techniques de diffusion et de traçabilité existent et comportent des contrôles serveur utiles (**CODE**). Le poste ne dispose pas encore d'un parcours Communication/Relations usagers raccordé à ces services dans le shell étudié (**INDISPONIBLE**). L'accord de diffusion logiciel reste **À ARBITRER**, de même que les pouvoirs éventuels de publication publique. Aucun constat VISIBLE, TESTÉ, livraison email ou réception humaine n'est revendiqué par cet auditeur.
