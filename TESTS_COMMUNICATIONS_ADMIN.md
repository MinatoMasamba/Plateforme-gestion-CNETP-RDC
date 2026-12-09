# Tests du Centre de communication CNE-ITP

**Date :** 6 décembre 2026
**Branche :** `feature/centre-communication-admin-2026-12-06`
**Environnement :** base SQLite de test, backend e-mail `locmem`, Celery eager, aucun envoi réel.

## 1. Environnement d’exécution

Le virtualenv livré (`mon_env`) contenait des binaires x86_64 alors que l’environnement d’exécution est aarch64 et que `/usr/bin/python3` était absent. Pour exécuter les tests localement :

1. installation de Python 3.13 côté Debian ;
2. ajout d’un `sitecustomize.py` temporaire dans `/tmp/pyshim` pour ajouter les paquets Python purs du virtualenv en fin de `sys.path` ;
3. exécution avec :

```bash
PYTHONPATH=/tmp/pyshim /usr/bin/python3 -m pytest tests/test_communication_center.py -q --no-migrations
```

Ce shim est un aménagement local de l’environnement de travail ; il ne modifie pas le dépôt et n’est pas destiné à la production.

`--no-migrations` est utilisé pour éviter d’appliquer l’intégralité des migrations du dépôt, dont certaines sont longues et sans rapport avec le centre de communication. Les migrations du centre sont vérifiées séparément par `makemigrations --check`.

## 2. Tests automatisés ajoutés

Fichier : `tests/test_communication_center.py`.

| Test | Ce qui est vérifié |
|---|---|
| `test_console_access_requires_console_membership` | un utilisateur hors console reçoit 403 ; un superutilisateur accède à l’accueil et à la création. |
| `test_create_edit_and_attach_pdf` | création d’un brouillon, modification, ajout d’un PDF valide, refus d’un exécutable. |
| `test_official_number_only_for_official_kind` | une note ne consomme aucun numéro ; un communiqué officiel reçoit un numéro unique. |
| `test_audience_deduplicates_and_reports_invalid_addresses` | déduplication par adresse, exclusion motivée, avertissement pour adresse invalide. |
| `test_submit_approve_send_once_and_preserve_snapshot` | soumission, approbation, envoi, un seul e-mail, aucun CC/BCC, pièce jointe, snapshot immuable, non-répétition. |
| `test_provider_failure_then_retry_without_double_send` | échec fournisseur, statut `FAILED`, relance des seuls échecs, historique `FAILED` puis `SENT`, pas de doublon. |
| `test_test_send_is_restricted_and_does_not_change_status` | test vers adresse interne autorisée, refus d’une adresse externe, statut inchangé. |
| `test_send_requires_explicit_confirmation` | envoi collectif refusé sans confirmation explicite. |
| `test_archive_search_export_and_attachment_permissions` | recherche d’archive, export CSV, téléchargement par le destinataire, refus pour un tiers, accès au suivi refusé au destinataire. |

## 3. Résultats

```text
9 passed
```

Commande :

```bash
PYTHONPATH=/tmp/pyshim /usr/bin/python3 -m pytest tests/test_communication_center.py -q --no-migrations
```

Tests de non-régression de la console :

```text
13 passed
```

Commande :

```bash
PYTHONPATH=/tmp/pyshim /usr/bin/python3 -m pytest apps/dashboard/test_console.py -q --no-migrations
```

Tests existants de messagerie institutionnelle :

- 17 tests exécutés avec succès ;
- 1 test préexistant (`test_report_templates_versions_and_exports`) échoue uniquement avec `--no-migrations`, car il dépend d’une migration de données qui crée `STReportTemplate(system_code='activity')`. Ce n’est pas une régression du centre de communication.

## 4. Vérifications statiques

```bash
PYTHONPATH=/tmp/pyshim /usr/bin/python3 manage.py check
```

Résultat :

```text
System check identified no issues (0 silenced).
```

```bash
PYTHONPATH=/tmp/pyshim /usr/bin/python3 manage.py makemigrations --check --dry-run
```

Résultat :

```text
No changes detected
```

## 5. Scénarios manuels recommandés avant production

1. Créer un brouillon de note d’information et l’enregistrer.
2. Ajouter un PDF valide, puis tenter un fichier `.exe` : refus attendu.
3. Sélectionner une SC, un GT, la coordination ST et un rôle.
4. Vérifier le rapport : retenus, exclus, doublons, adresses invalides.
5. Ouvrir l’aperçu dans un onglet et vérifier le rendu desktop/mobile.
6. Envoyer un test vers une adresse interne autorisée.
7. Soumettre à approbation avec un compte auteur.
8. Approuver avec un autre compte habilité : l’auto-approbation doit être refusée.
9. Lancer l’envoi collectif sans cocher la confirmation : refus attendu.
10. Lancer l’envoi collectif avec confirmation.
11. Vérifier le suivi : aucun statut « Envoyé » avant le résultat fournisseur.
12. Simuler un échec SMTP et vérifier que la relance ne renvoie qu’aux destinataires en échec.
13. Modifier le brouillon après envoi : le contenu réellement envoyé doit rester intact.
14. Rechercher la communication dans les archives et exporter le CSV.
15. Vérifier qu’un destinataire ne peut pas consulter la liste nominative complète.

## 6. Points de vigilance

- Les tests utilisent `locmem` : aucun e-mail ne quitte la machine.
- Le statut `SENT` signifie « accepté par le fournisseur », pas « lu ».
- La validation d’adresse est syntaxique ; elle ne garantit pas l’existence de la boîte.
- Les tests ne couvrent pas encore un vrai serveur SMTP ni un webhook de statut fournisseur.
- Les migrations complètes du dépôt n’ont pas été rejouées intégralement à cause de leur durée ; les migrations du centre sont cohérentes avec les modèles (`makemigrations --check`).
