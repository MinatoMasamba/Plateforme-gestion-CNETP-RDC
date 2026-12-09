import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import 'local_database.dart';

/// Dépôt « offline-first » : le cache local est lu immédiatement, puis la
/// réponse réseau vient l'actualiser (stale-while-revalidate).
class CachedRepository {
  CachedRepository._();

  static final CachedRepository instance = CachedRepository._();

  /// Charge une liste depuis un endpoint, en servant d'abord le cache.
  ///
  /// [onResult] est appelé deux fois (cache puis réseau) lorsque le réseau
  /// répond ; une seule fois (cache) hors connexion.
  Future<void> list({
    required String path,
    required String cacheKey,
    required void Function(dynamic data, bool fromCache) onResult,
    required void Function() onOffline,
  }) async {
    final cached = await LocalDatabase.instance.read(cacheKey);
    if (cached != null) {
      onResult(cached, true);
    }

    try {
      final response = await ApiClient.dio.get<List<dynamic>>(path);
      final data = response.data;
      await LocalDatabase.instance.write(cacheKey, data);
      onResult(data, false);
    } catch (e) {
      debugPrint('CachedRepository.list($path) échoué : $e');
      if (cached == null) {
        onOffline();
      }
    }
  }

  /// Charge un objet JSON et le met en cache.
  Future<dynamic> object(String path, String cacheKey) async {
    final cached = await LocalDatabase.instance.read(cacheKey);
    try {
      final response = await ApiClient.dio.get<Map<String, dynamic>>(path);
      final data = response.data;
      await LocalDatabase.instance.write(cacheKey, data);
      return data;
    } catch (e) {
      debugPrint('CachedRepository.object($path) échoué : $e');
      return cached;
    }
  }

  /// Lecture simple du cache (sans réseau).
  Future<dynamic> readCache(String key) => LocalDatabase.instance.read(key);

  /// Écrit une valeur dans le cache (par ex. après une mutation locale).
  Future<void> writeCache(String key, dynamic value) =>
      LocalDatabase.instance.write(key, value);
}
