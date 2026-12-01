# Build: identity from a design session

When `.sauces/identity/identity.json` exists, the person designed the app with Sauces. Apply it on top of the platform reference; the approved plan still decides what gets built.

## Voice

Any copy build has to write that the design didn't show (empty states, error messages, accessibility labels, confirmation text) follows `voice.rules` and the tone of `voice.examples`. Keep it short and plain like the examples. It still goes through the project's string catalogs with translate TODOs for other locales; never invent a translation.

## Fonts

Use `type.heading` and `type.body`. System fonts need nothing. For an OFL font, download it from its `source_url` (Google Fonts) only when the plan's dependency list includes it, keep its license file next to the font, and register it the platform's way:

| Platform | Where fonts go |
|---|---|
| `flutter` | `assets/fonts/` declared under `flutter: fonts:` in `pubspec.yaml`, or the `google_fonts` package if the project already uses it |
| `android-compose` | `res/font/` (lowercase file names), a `FontFamily` in the theme's `Type.kt` |
| `kmp-cmp` | `commonMain/composeResources/font/`, `Font(Res.font.…)` in the shared theme |
| `ios-swiftui` | the app target's resources, listed under `UIAppFonts` in `Info.plist`; `Font.custom` in the theme |
| `react-native` | `expo-font` (`useFonts` or the config plugin) in Expo; `react-native.config.js` assets in bare |
| `web-react` | `next/font/google` or `next/font/local` in Next.js; `@font-face` with self-hosted files in Vite |
| `web-vue` | `@font-face` with self-hosted files in Vite; `@nuxt/fonts` only if the project already uses it, else `@font-face` |
| `web-html` | `@font-face` with self-hosted files under the site's fonts folder |

Without the dependency in the plan, use the platform's closest system font, leave a `TODO(sauces): add <family> (<license>)` and say so in the summary. Never add a font with an unknown or non-open license.

## Icons and motion

Use the icon set named in `icons.set` when the project has no icon library of its own (the plan lists it as a dependency); otherwise map to the project's library at the identity's stroke weight. Motion durations follow `motion.duration_ms` and always respect the platform's reduced-motion setting.

## Don't

- Don't reintroduce anything in `anti`.
- Don't restyle the identity's colors, radii or fonts "to match best practice": the person approved them. Suggestions go through the plan's design suggestions.
