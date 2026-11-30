# web-vue-vite (Sauces test fixture)

A small Vue 3 + Vite + TypeScript app used by Sauces tests and evals as an existing `web-vue` project.

- Components: `src/components/{Button,TextField,Card}/` (`<script setup lang="ts">` SFCs with scoped styles).
- Tokens: CSS custom properties in `src/theme/tokens.css`.
- i18n: vue-i18n (Composition API), `src/i18n/index.ts`, catalogs in `src/i18n/locales/{en,ar}.json`. Arabic is right-to-left; the setup sets `<html lang dir>` and registers Arabic plural rules.
- Screen: `src/screens/HomeView.vue` (takes its state as props, emits events).
- Tests: Vitest + Vue Test Utils (`npm test`).

Scripts: `npm run build`, `npm run typecheck`, `npm test`.

Deliberate gaps (Sauces should not copy them): `Card.vue` has one hard-coded color and one `margin-left`.
