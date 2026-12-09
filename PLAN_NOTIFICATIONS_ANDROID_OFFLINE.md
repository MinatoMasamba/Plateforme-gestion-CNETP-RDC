# PLAN — Notifications push Android + persistance hors connexion

Objectif : (1) faire émettre à l'app Flutter des notifications système **avec son** comme WhatsApp, sur **Android uniquement** ; (2) permettre à l'app de **conserver et afficher ses informations sans connexion**.

## 0. État actuel (constat)

| Couche | Existant | Manquant |
|---|---|---|
| Backend | `PushToken` + `PushTokenViewSet` (`/api/v1/mobile/push-tokens`, `api/v1/urls.py:137`), `Notification`/`NotificationViewSet` (`/api/v1/mobile/notifications`), `dispatch_notification` (FCM) dans `apps/mobileapp/tasks.py` | message FCM **sans `channel_id` ni `sound`** |
| Flutter (deps) | `dio`, `flutter_riverpod`, `go_router`, `shared_preferences`, `livekit_client`… | **pas de `firebase_messaging`, ni `flutter_local_notifications`, ni base locale** |
| Flutter (données) | notifications via `Timer.periodic(60s)` (`expert_screen.dart:250`) → `GET /api/v1/mobile/notifications/` ; `NetworkFailoverManager` déjà présent (`core/network/`) | aucune persistance locale des listes/notifications |
| Auth/token | `shared_preferences` pour refresh token (auth_controller) | aucun enregistrement de `PushToken` côté app |

Cause racine de l'absence de notification/son : **chaîne incomplète sur 3 maillons** (pas de SDK push, aucun token enregistré, message FCM sans son).

---

## PARTIE A — Notifications push Android (FCM)

### A1. Backend — rendre le message FCM sonore (1 fichier)
Fichier : `apps/mobileapp/tasks.py`, fonction `dispatch_notification` (~l.175-190).

Ajouter un canal Android et le son par défaut au `AndroidConfig` :
```python
android=messaging.AndroidConfig(
    priority='high' if notification.priority in ('HIGH', 'URGENT') else 'normal',
    notification=messaging.AndroidNotification(
        channel_id='cnetp_general',
        default_sound=True,
        # sound='default'  # optionnel, 'default' est le son système
    ),
),
```
- Le `channel_id` doit correspondre à un canal créé côté app (A4).
- (iOS hors périmètre ; on peut néanmoins ajouter `apns=... aps sound` plus tard.)

Critère : `NotificationLog(provider='FCM', status='SENT')` réel et le téléphone joue le son système.

### A2. Dépendances Flutter (1 fichier)
Fichier : `flutter_app/pubspec.yaml`.
Ajouter :
```yaml
firebase_core: ^3.x
firebase_messaging: ^15.x
flutter_local_notifications: ^17.x
```
(Versions à aligner sur la contrainte Dart/Flutter du projet.)

### A3. Configuration Android
Fichiers : `flutter_app/android/`.
1. Placer **`google-services.json`** dans `android/app/` (fourni par la console Firebase ; **ne jamais commiter**).
2. `android/settings.gradle(.kts)` : plugin `com.google.gms.google-services`.
3. `android/build.gradle(.kts)` : `classpath 'com.google.gms:google-services:4.4.x'`.
4. `android/app/build.gradle(.kts)` : `apply plugin: 'com.google.gms.google-services'` ; `minSdk` ≥ 21.
5. `android/app/src/main/AndroidManifest.xml` :
   - permission `<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>`
   - (optionnel) récepteur/méta pour l'icône par défaut.

### A4. Initialisation + canal + permission
Nouveau fichier : `flutter_app/lib/core/notifications/push_service.dart`.
- `main()` → `WidgetsFlutterBinding.ensureInitialized()` → `Firebase.initializeApp()` → `PushService.init()`.
- Créer le canal via `flutter_local_notifications` :
  `AndroidNotificationChannel('cnetp_general', 'Notifications CNE-ITP', importance: Importance.high, playSound: true)`.
- Demander la permission : Android 13+ → `flutter_local_notifications` `requestNotificationsPermission()`.

### A5. Enregistrement du token
Dans `PushService` :
- `FirebaseMessaging.instance.getToken()` → `POST /api/v1/mobile/push-tokens` avec `{ token, device_type:'android', device_name:<Build.MODEL> }` (dio, via `ApiClient`).
- `FirebaseMessaging.instance.onTokenRefresh` → re-POST.
- Le `PushTokenViewSet` existe déjà et attache le token à l'utilisateur (`perform_create`).

### A6. Affichage des notifications (premier plan / arrière-plan)
Dans `PushService` :
- `FirebaseMessaging.onMessage` (app au premier plan) → `flutter_local_notifications.show(...)` (canal `cnetp_general`, son).
- `FirebaseMessaging.onBackgroundMessage` → afficher via `flutter_local_notifications` (le message doit être `notification` + `data`, cf. A1 : le payload contient déjà `data` avec `notification_id`/`type`).
- `onNotificationTap` → naviguer (go_router) vers l'écran cible selon `data['type']`.

### A7. Tests / acceptation
- Envoyer une notification (admin/seed) → le téléphone sonne et affiche une bannière, app ouverte **et** fermée.
- Vérifier `PushToken` créé côté backend ; `NotificationLog` = `SENT` (FCM), pas `SIMULATED`.
- Android 13 : accepter la boîte de dialogue `POST_NOTIFICATIONS`.

---

## PARTIE B — Persistance hors connexion (« garder ses infos »)

### B1. Choix du stockage local
Ajouter **`sqflite`** (`flutter_app/pubspec.yaml`) : SQLite natif, fiable, transactionnel.
- Alternative plus légère : `hive`/`isar` (pur Dart). **Recommandation : `sqflite`** pour les listes/relations, ou `isar` si on préfère l'absence de codegen SQL.
- `shared_preferences` reste pour les réglages/tokens simples (déjà utilisé).

### B2. Couche de cache « offline-first » (Riverpod)
Nouveau dossier : `flutter_app/lib/core/storage/`.
- `local_database.dart` : ouverture + migration de la base (tables : `cache_entry(key, payload, fetched_at)` + `notifications(...)`).
- `cached_repository.dart` : pattern **stale-while-revalidate** :
  1. lire le cache local → renvoyer immédiatement (l'app affiche les données même hors ligne) ;
  2. lancer la requête réseau → en cas de succès, écraser le cache + mettre à jour l'état Riverpod ;
  3. en cas d'échec réseau, garder le cache (et marquer l'état « hors ligne »).

### B3. Données à mettre en cache (priorité)
| Donnée | Endpoint | Priorité |
|---|---|---|
| Notifications | `/api/v1/mobile/notifications/` | Haute |
| Profil expert | `/api/v1/mobile/...profile` | Haute |
| Liste des dossiers/normes (CTC/expert) | endpoint dossier | Haute |
| Détail d'une norme | endpoint détail | Moyenne |
| Réunions | endpoint réunions | Moyenne |
| Préférences de notification | endpoint prefs | Basse |

### B4. Détection de connectivité
Réutiliser `NetworkFailoverManager` (déjà en place) + un état Riverpod `connectivityProvider` :
- quand la requête échoue par `NetworkFailoverException`, basculer l'UI en mode « hors connexion » et servir le cache ;
- afficher un bandeau discret « Hors connexion — données enregistrées » (pas de popup bloquante).

### B5. Synchronisation
- Au démarrage et à chaque reconnexion : re-télécharger les listes et mettre à jour le cache.
- Conserver le `Timer.periodic` pour le **compte de non-lus**, mais la **liste** doit venir du cache (affichage instantané).

### B6. Sécurité
- Ne **pas** stocker de jetons sensibles supplémentaires ; seuls le refresh token (déjà en `shared_preferences`) et les données métier en clair sont autorisés.
- Pas de données de paiement/secret dans le cache.

---

## Fichiers à créer / modifier (récapitulatif)

| Fichier | Action |
|---|---|
| `apps/mobileapp/tasks.py` | Modifier (channel_id + default_sound) |
| `flutter_app/pubspec.yaml` | Modifier (firebase_core, firebase_messaging, flutter_local_notifications, sqflite) |
| `flutter_app/android/app/google-services.json` | Créer (non commité) |
| `flutter_app/android/*.gradle*` + `AndroidManifest.xml` | Modifier |
| `flutter_app/lib/core/notifications/push_service.dart` | Créer |
| `flutter_app/lib/core/storage/local_database.dart` | Créer |
| `flutter_app/lib/core/storage/cached_repository.dart` | Créer |
| `flutter_app/lib/core/network/connectivity_provider.dart` | Créer |
| `flutter_app/lib/main.dart` | Modifier (init Firebase + PushService) |
| `flutter_app/lib/features/expert/widgets/expert_notifications_tab.dart` | Modifier (lire via cache) |

## Critères d'acceptation globaux
1. Notification système **avec son** reçue app ouverte **et** fermée (Android).
2. `PushToken` enregistré côté backend ; log FCM `SENT` (non simulé).
3. Coupure réseau → les notifications, le profil et les dossiers restent **lisibles** depuis le cache.
4. Retour du réseau → rafraîchissement automatique et mise à jour du cache.

## Séquencement suggéré
1. **A1** (backend sonore) → testable via un simple POST de notification.
2. **A2→A6** (push Flutter) → livrable « notification + son ».
3. **B1→B5** (offline) → livrable « app utilisable hors connexion ».
4. Tests finaux + `flutter analyze` + `flutter test`.
