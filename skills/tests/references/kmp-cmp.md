# UI tests: Compose Multiplatform

Shared screens live in `commonMain`; test them once in common code where the tooling allows, and on one host for screenshots.

## Screenshots
- Existing tooling first (`screenshot_tooling.tool`): usually Roborazzi or Paparazzi on the Android host.
- None: suggest **Roborazzi on the Android side**, rendering the `commonMain` screen from `androidUnitTest` (or the Android app module's `src/test`) with Robolectric, as in `android-compose.md`. Roborazzi also has desktop and iOS support for Compose Multiplatform, but it is less mature: use it only when the project already runs it.
- Use the shared theme and the shared fonts from `composeResources`; Compose resources in Robolectric tests may need the project's existing test setup to load (check how existing tests do it).

## Flows
- Common UI tests: `@OptIn(ExperimentalTestApi::class) fun test() = runComposeUiTest { setContent { AppTheme { <Screen>(state) } }; onNodeWithText(…).performClick() }` in `commonTest`, with `compose.uiTest` (`org.jetbrains.compose.ui:ui-test`) as a test dependency. The API is marked experimental: check it is already in the project or ask before adding it.
- Read strings in common tests with `runBlocking { getString(Res.string.…) }` from Compose resources.
- Run them on the targets the project already tests (`desktopTest`, `iosSimulatorArm64Test`, Android host tests). A missing target is not added.
- Native host flows (Espresso/XCUITest in `androidApp`/`iosApp`) only when those test targets exist; follow `android-compose.md` / `ios-swiftui.md`.

## Accessibility
- Same semantics checks as `android-compose.md` (labels, `assertTouchHeightIsAtLeast(48.dp)`, font scale through a `LocalDensity` with `fontScale = 2f`, `LocalLayoutDirection` for RTL), written in `commonTest` so every target runs them.
- iOS: `performAccessibilityAudit()` only when `iosApp` has a UI test target.

## Run
Discover tasks with `./gradlew :<module>:tasks --group verification`; typical: `:<module>:allTests`, `:<module>:testDebugUnitTest`, `recordRoborazziDebug` / `verifyRoborazziDebug`.
