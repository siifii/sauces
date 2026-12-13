# UI tests: Flutter

## Screenshots
- Existing tooling first (`screenshot_tooling.tool`): plain `matchesGoldenFile`, `alchemist`, or another golden library the project uses. `golden_toolkit` is discontinued: keep using it if the project does, but don't add it.
- None: use `matchesGoldenFile` from `flutter_test` (SDK, no new dependency). One `testWidgets` per screen; pump each passed state with the seeded state holder inside the app's real theme and localization delegates, then `await expectLater(find.byType(<Screen>), matchesGoldenFile('goldens/<screen>--<state>.png'))`.
- Determinism: set `tester.view.physicalSize` and `tester.view.devicePixelRatio` (reset with `addTearDown(tester.view.reset)`), load the real fonts in `test/flutter_test_config.dart` (`FontLoader` with the font assets; without it text renders as boxes in the Ahem test font), disable animations by pumping to a settled frame.
- Record: `flutter test --update-goldens <file>`. Compare: `flutter test <file>`. Goldens differ between macOS, Linux and Windows: tag the tests (`@Tags(['golden'])`) and note where to record them.

## Flows
- `flutter_test` widget tests: `tester.enterText`, `tester.tap`, `tester.pumpAndSettle()`, `find.text(l10n.…)`, `find.bySemanticsLabel`. Drive the real Bloc/Cubit/Riverpod/Provider state holder the screen uses, with the project's mocks (`mocktail`, `bloc_test`) when they exist.
- Full-app flows only when `integration_test` (SDK) is already set up.

## Accessibility
- `final handle = tester.ensureSemantics();` then `await expectLater(tester, meetsGuideline(androidTapTargetGuideline))`, `iOSTapTargetGuideline`, `labeledTapTargetGuideline` and `textContrastGuideline`; `handle.dispose()`.
- Large text: wrap in `MediaQuery(data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(2)))` and assert `tester.takeException()` is null (no overflow errors).
- RTL: pump with the RTL locale (or `Directionality(textDirection: TextDirection.rtl)`).

## Run
`flutter test test/<path>`; `flutter analyze` on the new files.
