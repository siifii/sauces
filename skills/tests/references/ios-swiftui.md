# UI tests: iOS (SwiftUI)

## Screenshots
- Existing tooling first: Point-Free's `swift-snapshot-testing` (`import SnapshotTesting`) or the project's own snapshot runner.
- None: suggest `swift-snapshot-testing` (an SPM test dependency on the unit-test target only). Adding a package to an Xcode project changes project configuration: get the person's yes first.
- Test: `assertSnapshot(of: UIHostingController(rootView: <Screen>(state: …)), as: .image(on: .iPhone13))`, pinned to one device config. Name each snapshot after the state (`named: "<state>"`). Record by running with recording on (`withSnapshotTesting(record: .all) { … }` in 1.17+, `isRecording = true` in older versions), then run again with it off.
- Determinism: one simulator model and OS version for recording and checking (snapshots differ between them), fixed `\.locale`, `\.colorScheme`, `\.dynamicTypeSize`, the app's bundled fonts registered, animations off (`UIView.setAnimationsEnabled(false)`).
- Baselines land in `__Snapshots__/` next to the test file.

## Flows
- XCUITest in the existing UI test target: `let app = XCUIApplication()`, pass the project's existing launch arguments or environment to seed state, `app.launch()`, `app.textFields[…].typeText`, `app.buttons[…].tap()`, `XCTAssertTrue(app.staticTexts[…].waitForExistence(timeout:))`. Find elements by accessibility identifier or by localized text from the app bundle, never by hard-coded copy.
- No UI test target: write flows as unit tests against the view model / TCA reducer (`TestStore` when the project uses TCA) and say a UI test target would be needed for tap-through tests. Creating a target is a project change: ask.

## Accessibility
- `try app.performAccessibilityAudit()` (Xcode 15+, iOS 17+ simulator) in the UI test target: checks labels, contrast, hit regions, Dynamic Type clipping. Filter known false positives with its handler only with a reason in a comment.
- Without a UI test target: snapshot at `.environment(\.dynamicTypeSize, .accessibility3)` for large text, and check icon buttons have `.accessibilityLabel` in code review of the built views.
- Touch targets: 44×44 pt.
- RTL: `.environment(\.layoutDirection, .rightToLeft)` with the RTL locale.

## Run
`xcodebuild test -scheme <scheme> -destination 'platform=iOS Simulator,id=<udid>' -only-testing:<Target>/<Class>`; discover schemes and simulators first.
