import 'package:cnetp_app/core/storage/local_database.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Le cache local se désactive proprement sans sqflite', () async {
    const key = '/api/v1/mobile/expert/meetings/?ordering=date';
    final cache = LocalDatabase.instance;
    await cache.write(key, {'count': 1});
    expect(await cache.read(key), isNull);
    await cache.remove(key);
    await cache.clear();
    expect(cache.disabled, isTrue);
    await expectLater(cache.database, throwsA(isA<StateError>()));
  });
}