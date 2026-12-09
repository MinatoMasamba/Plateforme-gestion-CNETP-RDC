import 'dart:convert';
import 'dart:typed_data';

import 'package:cnetp_app/core/api/api_client.dart';
import 'package:cnetp_app/features/expert/widgets/expert_history_tab.dart';
import 'package:cnetp_app/features/expert/widgets/expert_module.dart';
import 'package:cnetp_app/features/expert/widgets/expert_theme.dart';
import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

class _LayoutAdapter implements HttpClientAdapter {
  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? stream,
    Future<void>? cancel,
  ) async {
    return ResponseBody.fromString(
      jsonEncode(<dynamic>[]),
      200,
      headers: {
        Headers.contentTypeHeader: ['application/json'],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

const _phase = String.fromEnvironment(
  'EXPERT_LAYOUT_PHASE',
  defaultValue: 'after',
);

Widget _page({
  required bool dark,
  required Widget child,
  required double rail,
}) {
  final palette = dark ? ExpertPalette.dark : ExpertPalette.light;
  return MaterialApp(
    home: ExpertTheme(
      palette: palette,
      child: Builder(
        builder: (context) {
          return Theme(
            data: expertMaterialTheme(context, palette),
            child: Scaffold(
              backgroundColor: palette.bg,
              body: RepaintBoundary(
                key: const ValueKey('layout-capture'),
                child: ColoredBox(
                  color: palette.bg,
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (rail > 0)
                        SizedBox(
                          width: rail,
                          child: ColoredBox(color: palette.sidebar),
                        ),
                      Expanded(child: child),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    final loader = FontLoader('Inter')
      ..addFont(rootBundle.load('assets/fonts/Inter.ttf'));
    await loader.load();
  });
  late HttpClientAdapter previous;
  setUp(() {
    SharedPreferences.setMockInitialValues({});
    previous = ApiClient.dio.httpClientAdapter;
    ApiClient.dio.httpClientAdapter = _LayoutAdapter();
  });
  tearDown(() => ApiClient.dio.httpClientAdapter = previous);

  for (final viewport in const [Size(800, 800), Size(600, 800)]) {
    final rail = viewport.width == 800 ? 280.0 : 0.0;
    for (final dark in [false, true]) {
      for (final history in [true, false]) {
        final label = history ? 'history' : 'module';
        final mode = dark ? 'dark' : 'light';
        testWidgets('$label $mode ${viewport.width.toInt()} local layout', (
          tester,
        ) async {
          tester.view.physicalSize = viewport;
          tester.view.devicePixelRatio = 1;
          addTearDown(tester.view.reset);
          final child = history
              ? const ExpertHistoryTab(docId: '1', docTitle: 'Norme de recette')
              : ExpertModule(
                  title: 'Réunions',
                  endpoints: const {},
                  builder: (state) => KeyedSubtree(
                    key: const ValueKey('module-card'),
                    child: state.card('Réunions planifiées', [
                      const Text('Aucune réunion planifiée.'),
                    ]),
                  ),
                );
          await tester.pumpWidget(_page(dark: dark, child: child, rail: rail));
          await tester.runAsync(() async {
            await Future<void>.delayed(const Duration(milliseconds: 80));
          });
          await tester.pumpAndSettle(const Duration(milliseconds: 50));
          expect(tester.takeException(), isNull);
          if (_phase == 'after') {
            final available = viewport.width - rail;
            final side = available < 560 ? 16.0 : 24.0;
            final outerScroll = find.byType(SingleChildScrollView).first;
            expect(
              tester.widget<SingleChildScrollView>(outerScroll).padding,
              EdgeInsets.fromLTRB(side, side, side, expertFabClearance),
            );
            if (!history) {
              expect(
                tester.getSize(find.byKey(const ValueKey('module-card'))).width,
                available - side * 2,
              );
              expect(
                tester.widget<Text>(find.text('Réunions')).style?.fontSize,
                ExpertType.pageTitle,
              );
              final contentColumn = find
                  .ancestor(
                    of: find.byKey(const ValueKey('module-card')),
                    matching: find.byType(Column),
                  )
                  .first;
              expect(
                tester.getSize(contentColumn).height,
                greaterThanOrEqualTo(
                  viewport.height - side - expertFabClearance,
                ),
              );
              expect(
                DefaultTextStyle.of(
                  tester.element(find.text('Aucune réunion planifiée.')),
                ).style.fontFamily,
                'Inter',
              );
            }
          }
          await expectLater(
            find.byKey(const ValueKey('layout-capture')),
            matchesGoldenFile(
              '../../audit_cne_itp_supervise_codex_20261123/06_PREUVES/FLUTTER_REUNIONS/$_phase/${label}_${mode}_${viewport.width.toInt()}.png',
            ),
          );
        });
      }
    }
  }
}
