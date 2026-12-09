# Session persistante et filtre temporel

Cause reproduite : requêtes GED refusées avec 403/token_not_valid après expiration du jeton d’accès. Le filtre changeait de libellé malgré l’échec et le graphique conservait les anciennes données sans afficher l’erreur.

Corrections :
- Renouvellement du jeton d’accès puis nouvelle tentative de la requête originale, période conservée.
- Renouvellement partagé entre requêtes concurrentes et validation de session au démarrage.
- Appel de renouvellement sans ancien jeton d’accès dans les en-têtes.
- Enregistrement immédiat du refresh token renouvelé avant le bootstrap.
- Conservation de la session en cas d’indisponibilité réseau; reconnexion requise si le refresh token est définitivement refusé.
- Période du filtre validée uniquement après réception des nouvelles données; message visible en cas d’échec.

Vérifications : 21 tests ciblés réussis (authentification, concurrence, session stockée, bootstrap indisponible, refus définitif, périodes et régressions GED). Vérification navigateur : 7 jours du 02/11 au 08/11/2026; 90 jours du 11/08 au 08/11/2026. Les captures sont dans ce dossier.

Contrôle final : rechargement complet du navigateur effectué sans saisie d’identifiant ni mot de passe; espace CTC et données chargés. Analyse Flutter globale : aucune erreur après correction des sept remarques de style dans les tests.
