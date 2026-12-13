# UI tests: Android (Jetpack Compose)

## Screenshots
- Existing tooling first (`screenshot_tooling.tool`): Roborazzi, Paparazzi, or Compose Preview Screenshot Testing. Use the module and source set it is configured in.
- None: suggest **Roborazzi** (runs on the JVM with Robolectric, no device; adds the `io.github.takahirom.roborazzi` Gradle plugin and test dependencies). If the project already runs Paparazzi elsewhere, suggest that instead. Compose Preview Screenshot Testing (`com.android.compose.screenshot`) is still marked experimental: offer it only when the project already uses it.
- Roborazzi: a Robolectric test (`@RunWith(AndroidJUnit4::class)`, `@GraphicsMode(GraphicsMode.Mode.NATIVE)`, `@Config(qualifiers = "w390dp-h844dp-xxhdpi")` matched to the reference) with `createComposeRule()`, set content in the app theme with the seeded state, then `composeRule.onRoot().captureRoboImage("<screen>--<state>.png")` (or the project's configured output folder). Record: `./gradlew :<module>:recordRoborazzi<Variant>`; compare: `verifyRoborazzi<Variant>`.
- Paparazzi: `@get:Rule val paparazzi = Paparazzi(deviceConfig = …)`, `paparazzi.snapshot { … }`. Record: `recordPaparazzi<Variant>`; compare: `verifyPaparazzi<Variant>`.
- Determinism: fixed device config and font scale, the app theme with its bundled fonts, `composeRule.mainClock.autoAdvance = false` for animated content.

## Flows
- Compose UI test: `createComposeRule()` (or `createAndroidComposeRule<…>()` when the project's tests need an Activity), `onNodeWithText(stringResource)`, `onNodeWithTag`, `performTextInput`, `performClick`, `assertIsDisplayed`, `assertIsSelected`. Read strings with `InstrumentationRegistry.getInstrumentation().targetContext.getString(R.string.…)` or the project's helper.
- Run where the project's UI tests run: Robolectric (`src/test`) or instrumentation (`src/androidTest`). Drive the real ViewModel/state holder with the project's fakes and DI test setup (Hilt `@HiltAndroidTest`, Koin test modules).

## Accessibility
- Labels: `val hasLabel = SemanticsMatcher("has a label") { SemanticsProperties.ContentDescription in it.config || SemanticsProperties.Text in it.config }`, then `onAllNodes(hasClickAction()).assertAll(hasLabel)` on the merged tree. Meaningful images: `SemanticsMatcher.keyIsDefined(SemanticsProperties.ContentDescription)`; decorative ones pass `contentDescription = null`.
- Touch targets: `assertTouchHeightIsAtLeast(48.dp)` and `assertTouchWidthIsAtLeast(48.dp)` on each clickable node.
- Large text: `DeviceConfigurationOverride(DeviceConfigurationOverride.FontScale(2f)) { … }` (Compose UI test 1.7+; older versions: provide a `LocalDensity` with `fontScale = 2f`), then assert texts are displayed.
- Automated checks: newer Compose UI test versions offer accessibility checks (`enableAccessibilityChecks()` from the `ui-test-junit4-accessibility` artifact). Check the project's Compose version before using it; it is a new dependency.
- RTL: `DeviceConfigurationOverride.LayoutDirection(LayoutDirection.Rtl)` or `CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl)`.

## Run
`./gradlew :<module>:test<Variant>UnitTest --tests '<class>'` (Robolectric) or `connected<Variant>AndroidTest` with the class filter; discover module and variant names from Gradle.
