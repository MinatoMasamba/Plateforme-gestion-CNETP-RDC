# Résultats des tests initiaux

Date : 30/11/2026. Branche : `feature/consolidation-post-atelier-2026-11-30`.

## Commandes et résultats réellement exécutés

| Commande | Résultat |
|---|---|
| `python manage.py check` (settings_test) | **OK** — `System check identified no issues (0 silenced).` |
| `pytest apps/documents/test_api_confidentiality.py apps/dashboard/test_downloads.py apps/dashboard/tests.py -q --no-migrations --reuse-db` | **16 passed, 7 subtests passed** |
| `makemigrations documents` | Migration `0004_documentdownloadevent` créée |

## Détail des tests exécutés

### Confidentialité API documents (nouveaux)
- API `/api/v1/documents/`, `/api/v1/documents-bridge/`, `/api/v1/collaborators/` : anonymes refusés.
- Un utilisateur authentifié ne voit pas les documents privés d'autrui.
- Le détail d'un document privé d'autrui renvoie 404.
- Un membre du staff voit tous les documents.
- `documents-bridge` filtre les documents privés.

### Téléchargements (nouveaux)
- Téléchargement document : authentification obligatoire.
- Document public : enregistrement de « qui a téléchargé ».
- Document privé : interdit à un autre utilisateur.
- Propriétaire : autorisé.
- `/media/documents/...` : authentification obligatoire même pour un document public.
- Page console `/dashboard/administration/telechargements/` : accès protégé et historique affiché.

### Non-régression dashboard
- `apps/dashboard/tests.py` : accès intelligence, exports, garde des documents privés.

## Non exécuté (à planifier)

- Suite complète `pytest` de tout le dépôt (volume important, émulation lente).
- Tests E2E navigateur (`-m e2e`, nécessite serveur live `daphne`).
- Flutter : `flutter analyze` / `flutter test` (chaîne Flutter non vérifiée dans cet environnement).
- `python manage.py check --deploy` (configuration de production non disponible).

## Limites

Le venv `mon_env` est x86_64 ; les tests ont été exécutés avec Python 3.12.16 (uv) et des
roues aarch64 installées dans `/tmp/pyextra`. Ce contournement est propre à l'environnement
de développement et ne doit pas être déployé.
