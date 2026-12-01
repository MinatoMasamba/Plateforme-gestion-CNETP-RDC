# État du serveur

**Accès serveur : INDISPONIBLE** depuis cet environnement d'exécution.

Conséquences :
- Impossible de comparer le commit Git du serveur avec `origin/main`.
- Impossible de vérifier les migrations réellement appliquées en production.
- Impossible de vérifier la configuration de déploiement effective, les services
  externes (Redis, SMTP, LiveKit, Drive) et les journaux d'exploitation.

Aucune modification n'a été effectuée sur un serveur de production.

## À faire dès qu'un accès est fourni

1. `git -C <deploy> rev-parse HEAD` et comparaison avec `origin/main`.
2. `python manage.py showmigrations --plan` sur la base de production (lecture seule).
3. Vérifier la présence de la migration `documents.0004_documentdownloadevent`.
4. Vérifier que nginx ne sert plus `/media/documents/` en direct.
5. Récupérer les journaux d'erreurs (sans données personnelles).
