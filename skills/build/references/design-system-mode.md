# Design-system mode (build)

Applies when `.sauces/design-system` exists or `.sauces/manifest.json` has `"mode": "design-system"`. Build order is unchanged: tokens → assets → atoms → molecules → organisms. There are no screens.

## Components

Each `new` component takes its variant properties as typed parameters (an enum or sealed type per property). Every variant must be reachable by parameters alone, because the preview and verify drive the component that way. Never hard-code a variant's styles outside the parameter mapping. Tokens and l10n only, as in the main build rules.

## Preview, per variant

- **Storybook present** (web: a `.storybook/` folder or the dependency): add a story per variant to the component's stories file, named from the variant id.
- **Otherwise** create one standalone gallery listing every variant of every built component. It is additive and never wired into app navigation, existing routes or the app entry point. Use the platform build reference for the exact folder; where an API is unknown, say so instead of inventing it:
  - web-react (Vite): `sauces-gallery.html` plus its entry module at the project root and `src/`. web-react (Next): a new `app/sauces-gallery/page.tsx`. web-vue (Vite): `sauces-gallery.html` plus its entry module. web-vue (Nuxt): a new `pages/sauces-gallery.vue`. web-svelte (Vite): `sauces-gallery.html` plus its entry module. web-svelte (SvelteKit): a new `src/routes/sauces-gallery/+page.svelte`. web-html: `sauces-gallery.html`.
  - android-compose: a `SaucesGallery` composable plus `@Preview`. ios-swiftui: a `SaucesGallery` view plus `#Preview`. flutter: a `SaucesGallery` widget. react-native: a `SaucesGallery` component. kmp-cmp: a `SaucesGallery` composable in `commonMain`.
- Record the gallery file and every story file with `sauces_state.py add-files generated` right after creating it.
