# Scan web-vue

- Read `package.json`, lockfiles and config files as text, without executing them (`vite.config.*`, `nuxt.config.*`, `tailwind.config.*`, `uno.config.*`): read, never run. The package manager is the lockfile's (`package-lock.json` npm, `pnpm-lock.yaml` pnpm, `yarn.lock` yarn, `bun.lock` bun).
- Classify first. A package with a runtime `react-native` or `expo` dependency is `react-native`; a `react` + `react-dom` app entry is `web-react` (see `web-react.md`). A project with a runtime `vue` dependency is **never `web-html`**, even when it also ships static HTML pages. `web-vue` needs `vue` plus an app entry:
  - Vite: `vite` with an `index.html` whose module script mounts Vue (`createApp(...).mount(...)`), under `src/main.ts` or `src/main.js`.
  - Nuxt: a `nuxt` dependency and `nuxt.config.*` at the root (read it as text; note `ssr`, `modules`, `app.baseURL`).
  A Vue component library without an app entry is not an app: report it in the summary, do not profile it.
- Follow the entry: Vite's `src/App.vue` (and its router view, when `vue-router` is present); Nuxt's `app.vue` and `pages/` (file-based routing) or `nuxt.config.*` `modules`. Note providers/plugins registered in `src/main.ts` (`app.use(...)`) or Nuxt modules.
- Styling and tokens. Record the styling system in `architecture` evidence and set `theme.tokens_source` to the file that defines tokens:
  - Tailwind v4: the CSS file with `@import "tailwindcss"` and an `@theme` block. Tailwind v3: `tailwind.config.*` `theme.extend`.
  - UnoCSS: `uno.config.*` `theme`.
  - CSS custom properties: the file defining `:root { --… }` (for example `src/assets/tokens.css`), imported once globally.
  - Scoped styles (`<style scoped>` per SFC) or CSS Modules (`<style module>`): the token file they read from.
- UI kit: record Vuetify (`vuetify` + its plugin registration), PrimeVue, Element Plus or shadcn-vue (`components.json` + `components/ui/`) in `architecture` evidence. Treat kit components the project wraps as reusable components.
- State: record the real pattern: Pinia (`defineStore`), Vuex (legacy, note it as such), or plain `ref`/`reactive`/`provide`/`inject` composables.
- Components: list reusable components from `components/`, `src/components/`, `ui/` and design-system packages, with prop names from `defineProps` (typed or runtime). Exclude route entries (`pages/*.vue`, `App.vue`, `app.vue`, layouts) and screens. Record a Storybook story only when the component has one (`*.stories.ts`).
- Localization: `system: "js-i18n"` for vue-i18n (`locales/*.json` or `messages` in the i18n plugin setup, `src/i18n/index.ts`) or `@nuxtjs/i18n` (`nuxt.config.*` `i18n.locales`, `i18n/locales/*.json` since v9, older projects `locales/*.json` or `lang/*.json`). Set `location` to the catalog folder, `locales` from the catalog files or the i18n config, and `rtl: true` when any locale is right-to-left (`ar`, `he`, `fa`, `ur`) or the code sets `dir="rtl"`. With no library, `system: "none"`.
- Tests: Vitest with Vue Test Utils (`@vue/test-utils`); note the `test` script.
- Screenshot tooling: record Playwright (`@playwright/test` + `playwright.config.*`) or Storybook test runner only when installed and runnable from a script. Vite's or Nuxt's dev server alone is not screenshot tooling.
- Run the Sauces linter with `--platform web-vue` over the components you listed and review each match before reporting it as a finding.
