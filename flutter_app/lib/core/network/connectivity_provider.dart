import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Indique si l'application est considérée « hors connexion ».
///
/// Positionné par `CachedRepository` (et, à terme, par le
/// `NetworkFailoverManager`) lorsqu'une requête réseau échoue ; réinitialisé
/// après une requête réussie.
final connectivityProvider = StateProvider<bool>((ref) => false);

/// Pont global « hors connexion », mis à jour par l'intercepteur de cache
/// HTTP (`ApiClient`) et consommable depuis n'importe quel écran.
final ValueNotifier<bool> appOffline = ValueNotifier<bool>(false);

/// Bascule l'état « hors connexion ».
void setOffline(WidgetRef ref, bool offline) {
  ref.read(connectivityProvider.notifier).state = offline;
}
