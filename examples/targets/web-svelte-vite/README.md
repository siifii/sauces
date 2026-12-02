# web-svelte-vite (Sauces test fixture)

A small Svelte 5 + Vite + TypeScript app used by Sauces tests and evals as an existing `web-svelte` project.

- Components: `src/components/{Button,TextField,Card}/` (runes: `$props()`, `$state()`, `$derived()`; snippets for slots; scoped styles).
- Tokens: CSS custom properties in `src/theme/tokens.css`.
- i18n: a small rune-based store, `src/i18n/index.svelte.ts`, catalogs in `src/i18n/locales/{en,ar}.json`. Arabic is right-to-left; `setLocale` sets `<html lang dir>` and handles Arabic's six plural forms.
- Screen: `src/screens/HomeView.svelte` (takes its state as props, calls callback props).
- Tests: Vitest + `@testing-library/svelte` on jsdom (`npm test`); Vite sets `resolve.conditions: ['browser']` so Svelte 5 mounts in jsdom.

Scripts: `npm run build`, `npm run typecheck` (`svelte-check`), `npm test`.

Deliberate gaps (Sauces should not copy them): `Card.svelte` has one hard-coded color and one `margin-left`.
