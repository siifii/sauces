# Demo: a dev-only component gallery

One place where a person or agent sees every reusable component in every variant and state, rendered in the app's real theme. It never ships to users, and it changes no existing file except where this table says so (and then only after asking).

## What the gallery shows

- One section per component from the guide (SKILL.md section 1), in cheat-sheet order, titled with the component name.
- Each variant and state the signature allows (enabled/disabled, loading, error, sizes), built from real parameters. Sample text comes from existing localization keys; when none fits, use the component name or a key the plan added. Never add strings to the catalogs for the gallery.
- Wrapped in the app's theme and localization setup, exactly as the app root does it (read the root to copy it). Light and dark when the theme has both; one right-to-left section when the project has an RTL locale.
- Colors, spacing and type come from the theme. No literal colors.

## Where it goes

Use the project's existing preview tool first: when Storybook, Widgetbook or a preview catalog is configured, add the gallery there and nothing else. Otherwise:

| Platform | Files | How the person opens it |
|---|---|---|
| `flutter` | `lib/gallery/component_gallery.dart` (a `ComponentGalleryPage`) and `lib/main_gallery.dart`, a second entry point that runs a `MaterialApp` with the app's theme, `localizationsDelegates` and `supportedLocales` and the gallery as `home`. Nothing imports it, so the release build never includes it. | `flutter run -t lib/main_gallery.dart` |
| `android-compose` | `ComponentGallery.kt` in the design-system package: a `@Composable ComponentGallery()` plus `@Preview(showBackground = true)`, a dark preview (`uiMode = Configuration.UI_MODE_NIGHT_YES`) and, with an RTL locale, `@Preview(locale = "ar")`, each wrapped in the app theme. | Android Studio's Preview pane |
| `ios-swiftui` | `ComponentGallery.swift` in the design-system folder, inside `#if DEBUG`: a `ComponentGallery` view and `#Preview` blocks (light, `.preferredColorScheme(.dark)`, and `.environment(\.layoutDirection, .rightToLeft)` with the RTL locale). Use `PreviewProvider` when the deployment target or Xcode version in use doesn't support `#Preview`. | Xcode's canvas |
| `kmp-cmp` | `ComponentGallery.kt` in `commonMain`, with the preview annotation the project already uses for its components (check an existing preview; don't guess the package). | the IDE preview, or a debug-only screen if the project has a dev menu |
| `react-native` | `ComponentGallery.tsx` in the components folder. Expo Router: `app/dev/gallery.tsx` that renders it and returns `<Redirect href="/" />` when `!__DEV__`. React Navigation: ask before registering it in the navigator, guarded by `__DEV__`. | the dev route, or the registered screen |
| `web-react` | Next.js App Router: `app/dev/components/page.tsx`, calling `notFound()` when `process.env.NODE_ENV === "production"`. Pages Router: `pages/dev/components.tsx` with the same guard in `getServerSideProps` or the component. Vite: `gallery.html` at the root plus `src/gallery.tsx`; Vite serves it in dev and leaves it out of the build unless it's added to `build.rollupOptions.input`. | `/dev/components`, or `/gallery.html` in dev |
| `web-vue` | Nuxt: `pages/dev/components.vue` that throws `createError({ statusCode: 404 })` when `import.meta.env.PROD`. Vite: `gallery.html` plus `src/gallery.ts` mounting a `ComponentGallery.vue`. | `/dev/components`, or `/gallery.html` in dev |
| `web-svelte` | SvelteKit: `src/routes/dev/components/+page.svelte` and a `+page.ts` that throws `error(404)` unless `dev` from `$app/environment`. Vite: `gallery.html` plus `src/gallery.ts` mounting `ComponentGallery.svelte`. | `/dev/components`, or `/gallery.html` in dev |
| `web-html` | `components.html` at the site root (or the existing styleguide page), with `<meta name="robots" content="noindex">`, using the custom elements and token stylesheet. | open the file or the dev server URL |

When a guard or API here doesn't exist in the project's framework version, say so and pick the closest documented way. Never install a preview tool.

## Check

- Run the platform's analyzer or type check on the gallery files (`flutter analyze`, the Gradle compile task, `tsc --noEmit`, `vue-tsc --noEmit`, `svelte-check`) and fix every error.
- Run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/lint_generated.py" --platform <platform> <gallery files>`. Component names as section titles are developer-facing, so a hard-coded string finding on a title is fine; fix every color finding and every other string.
