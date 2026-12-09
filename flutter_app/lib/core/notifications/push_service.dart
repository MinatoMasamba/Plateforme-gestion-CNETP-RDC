import 'dart:io' show Platform;

import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

import '../api/api_client.dart';

/// Canal Android commun aux notifications CNE-ITP (son système activé).
const String kPushChannelId = 'cnetp_general';
const String kPushChannelName = 'Notifications CNE-ITP';
const String kPushChannelDescription = 'Normes, réunions, votes et alertes CNE-ITP';

/// Service de notification push (Android).
///
/// - initialise Firebase sans faire planter l'app si `google-services.json`
///   n'est pas encore fourni (le push est alors simplement inactif) ;
/// - renvoie le token FCM au backend (`POST /api/v1/mobile/push-tokens/`) ;
/// - affiche une notification locale (avec son) quand l'app est au premier plan ;
/// - en arrière-plan/terminé, l'affichage système est assuré par FCM
///   (le backend envoie un payload `notification` + `data`).
class PushService {
  PushService._();

  static final PushService instance = PushService._();

  final FlutterLocalNotificationsPlugin _local =
      FlutterLocalNotificationsPlugin();

  bool _initialized = false;
  bool _firebaseAvailable = false;

  /// Hook de navigation lors d'un appui sur une notification (posé par main).
  Future<void> Function(Map<String, dynamic> data)? onMessageTap;

  Future<void> init() async {
    if (_initialized) return;
    _initialized = true;

    await _initLocalNotifications();
    await _initFirebase();
  }

  Future<void> _initLocalNotifications() async {
    const settings = InitializationSettings(
      android: AndroidInitializationSettings('@mipmap/ic_launcher'),
    );
    await _local.initialize(
      settings,
      onDidReceiveNotificationResponse: (response) {
        onMessageTap?.call(_parsePayload(response.payload));
      },
    );
    final android = _local.resolvePlatformSpecificImplementation<
        AndroidFlutterLocalNotificationsPlugin>();
    // Android 8+ : créer le canal (avec son) avant tout envoi.
    await android?.createNotificationChannel(
      const AndroidNotificationChannel(
        kPushChannelId,
        kPushChannelName,
        description: kPushChannelDescription,
        importance: Importance.high,
        playSound: true,
      ),
    );
    // Android 13+ : demander la permission de notification.
    await android?.requestNotificationsPermission();
  }

  Future<void> _initFirebase() async {
    try {
      await Firebase.initializeApp();
      _firebaseAvailable = true;
    } catch (e) {
      // Firebase non configuré (pas de google-services.json) : pas de push,
      // mais l'app continue normalement.
      debugPrint('PushService: Firebase indisponible ($e)');
      _firebaseAvailable = false;
      return;
    }

    final messaging = FirebaseMessaging.instance;
    await messaging.requestPermission();

    final token = await messaging.getToken();
    if (token != null && token.isNotEmpty) {
      await _registerToken(token);
    }
    messaging.onTokenRefresh.listen(_registerToken);

    // Premier plan : FCM n'affiche rien automatiquement → affichage local.
    FirebaseMessaging.onMessage.listen(_showForeground);
  }

  Future<void> _registerToken(String token) async {
    // Le push ne s'enregistre que pour un utilisateur authentifié.
    if (ApiClient.accessToken == null || ApiClient.accessToken!.isEmpty) {
      return;
    }
    try {
      await ApiClient.dio.post('/api/v1/mobile/push-tokens/', data: {
        'token': token,
        'device_type': 'android',
        'device_name': _deviceName(),
      });
    } catch (e) {
      debugPrint('PushService: enregistrement token échoué ($e)');
    }
  }

  String _deviceName() {
    if (kIsWeb) return 'web';
    try {
      return Platform.localHostname;
    } catch (_) {
      return 'android';
    }
  }

  Future<void> _showForeground(RemoteMessage message) async {
    try {
      final title = message.notification?.title ?? 'CNE-ITP';
      final body = message.notification?.body ?? '';
      const details = NotificationDetails(
        android: AndroidNotificationDetails(
          kPushChannelId,
          kPushChannelName,
          channelDescription: kPushChannelDescription,
          importance: Importance.high,
          priority: Priority.high,
          playSound: true,
        ),
      );
      await _local.show(
        DateTime.now().millisecondsSinceEpoch ~/ 1000,
        title,
        body,
        details,
        payload: _encodePayload(message.data),
      );
    } catch (e) {
      debugPrint('PushService: affichage premier plan échoué ($e)');
    }
  }

  String _encodePayload(Map<String, dynamic> data) =>
      data.isEmpty ? '' : data.toString();

  Map<String, dynamic> _parsePayload(String? raw) {
    if (raw == null || raw.isEmpty) return const <String, dynamic>{};
    // Les clés FCM sont des chaînes ; on les renvoie telles quelles.
    return <String, dynamic>{'raw': raw};
  }

  bool get firebaseAvailable => _firebaseAvailable;
}
