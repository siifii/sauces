# web-svelte-kit (Sauces test fixture)

A small SvelteKit + Svelte 5 + TypeScript app used by Sauces tests and evals as an existing `web-svelte` project.

- Components: `src/lib/components/{Button,TextField,Card}.svelte` (runes: `$props()`, `$state()`, `$derived()`; snippets for slots; scoped styles).
- Tokens: CSS custom properties in `src/lib/styles/tokens.css`, imported by `src/routes/+layout.svelte`.
- i18n: a small rune-based store, `src/lib/i18n/index.svelte.ts`, catalogs in `src/lib/i18n/locales/{en,ar}.json`. Arabic is right-to-left; `setLocale` sets `<html lang dir>` in the browser only (it is SSR-safe) and handles Arabic's six plural forms.
- Route: `src/routes/+page.svelte`.

Scripts: `npm run build`, `npm run typecheck` (`svelte-kit sync && svelte-check`).

Deliberate gap (Sauces should not copy it): `Card.svelte` has one physical `padding-left`.
