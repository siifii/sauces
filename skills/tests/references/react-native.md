# UI tests: React Native

## Screenshots
- Existing tooling first: a Maestro or Detox suite with screenshot comparison, or a Storybook-based visual test the project already runs.
- None: say plainly that React Native has no built-in PNG comparison in Jest. Jest `toMatchSnapshot()` stores the component tree, not an image, so it is not a screenshot test. Offer the device route only if the person wants it: Maestro or Detox flows that capture each seeded state, compared with a pixel-diff step in CI. Both are new tooling: ask, and say what it costs (a simulator/emulator in CI). When they decline, skip screenshots.

## Flows
- React Native Testing Library (`@testing-library/react-native`), which most projects already have: `render(<Screen …/>)` inside the app's providers (theme, i18n, navigation container, store), `screen.getByRole('button', { name: t('…') })`, `fireEvent.changeText`, `fireEvent.press` (or `userEvent` when the project uses it), `expect(…).toBeOnTheScreen()`.
- Mock what the screen calls with the project's existing mocks; navigation with its test helper. Expo Router: `renderRouter` from `expo-router/testing-library` when the project uses it.
- Device flows (Maestro YAML, Detox) only when that suite exists.

## Accessibility
- Labels: query interactive elements by role and name (`getByRole('button', { name })`); an element without `accessibilityLabel`/text and role fails the query. Images: `accessibilityLabel` unless `accessible={false}`.
- Touch targets: 48×48 dp Android / 44×44 pt iOS; check `style` sizes plus `hitSlop` of the built pressables.
- Large text: render with the text scale the project supports (`allowFontScaling` must not be turned off on body text) and check `maxFontSizeMultiplier` isn't below 2 for main copy; true layout clipping needs a device: say so.
- RTL: render with the RTL locale and `I18nManager` mocked to RTL the way the project's tests do.

## Run
The project's test script (`npm test -- <path>` / `yarn test <path>`); Maestro `maestro test <flow>.yaml`; Detox `detox test -c <config>`.
