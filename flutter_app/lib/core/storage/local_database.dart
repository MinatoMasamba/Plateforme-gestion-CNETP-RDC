import 'dart:convert';

import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

/// Base SQLite locale de l'application.
///
/// Utilisée pour conserver les données métier (notifications, dossiers,
/// profil…) afin que l'app reste utilisable **hors connexion**.
class LocalDatabase {
  LocalDatabase._();

  static final LocalDatabase instance = LocalDatabase._();

  static const String _dbName = 'cnetp_local.db';
  static const String _tableCache = 'cache_entry';

  Database? _db;

  /// Vrai quand sqflite n'a pas d'implémentation pour la plateforme courante
  /// (Linux/Windows desktop, tests unitaires) : le cache local est désactivé
  /// au lieu de faire échouer les écrans qui l'attendent.
  bool _unavailable = false;

  bool get disabled => _unavailable;

  Future<Database?> get _connection async {
    if (_unavailable) return null;
    final existing = _db;
    if (existing != null) return existing;
    try {
      final path = p.join(await getDatabasesPath(), _dbName);
      final db = await openDatabase(
        path,
        version: 1,
        onCreate: (db, version) async {
          await db.execute('''
            CREATE TABLE $_tableCache(
              key TEXT PRIMARY KEY,
              payload TEXT NOT NULL,
              fetched_at INTEGER NOT NULL
            )
          ''');
        },
      );
      _db = db;
      return db;
    } catch (_) {
      _unavailable = true;
      return null;
    }
  }

  Future<Database> get database async {
    final connection = await _connection;
    if (connection == null) {
      throw StateError('Stockage local indisponible sur cette plateforme.');
    }
    return connection;
  }

  /// Lit une entrée du cache (JSON décodé) ou `null` si absente.
  Future<dynamic> read(String key) async {
    final db = await _connection;
    if (db == null) return null;
    final rows = await db.query(
      _tableCache,
      columns: ['payload'],
      where: 'key = ?',
      whereArgs: [key],
      limit: 1,
    );
    if (rows.isEmpty) return null;
    try {
      return jsonDecode(rows.first['payload']! as String);
    } catch (_) {
      return rows.first['payload'];
    }
  }

  /// Écrit une entrée du cache (encodée en JSON).
  Future<void> write(String key, dynamic payload) async {
    final db = await _connection;
    if (db == null) return;
    await db.insert(
      _tableCache,
      {
        'key': key,
        'payload': jsonEncode(payload),
        'fetched_at': DateTime.now().millisecondsSinceEpoch,
      },
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }

  Future<void> remove(String key) async {
    final db = await _connection;
    if (db == null) return;
    await db.delete(_tableCache, where: 'key = ?', whereArgs: [key]);
  }

  Future<void> clear() async {
    final db = await _connection;
    if (db == null) return;
    await db.delete(_tableCache);
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
  }
}
