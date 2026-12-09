# Application initiale des migrations — hors essais d'audit

Instruction explicite de l'utilisateur : appliquer les migrations après mise à jour du dépôt. Opération réalisée avant les essais ; aucun schéma applicatif créé/modifié dans les sources.

Sauvegarde : API SQLite backup vers un répertoire privé `.local_backups/avant_migrations_audit_20261123_122259`, permissions répertoire 0700 et fichier 0600, contrôle SQLite integrity_check OK. Ceci ne constitue pas une restauration applicative complète.

`mon_env/bin/python manage.py migrate --noinput` :

```
Applying meetings.0007_meetingreminder... OK
Applying meetings.0008_processusverbaux_revision_reunion_document_links_and_more... OK
Applying mobileapp.0005_meeting_change_notifications... OK
Applying mobileapp.0006_client_diagnostic... OK
Applying norms.0014_expertresource... OK
Applying norms.0015_normeversion_content_format... OK
```

`mon_env/bin/python manage.py migrate --check` : code de sortie 0.
Les tests d'audit suivants utilisent des schémas et données synthétiques isolés, jamais cette base locale. Aucun compte réel ni dossier officiel créé ou modifié pour les essais.
