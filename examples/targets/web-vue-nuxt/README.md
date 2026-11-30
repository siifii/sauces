# web-vue-nuxt (Sauces test fixture)

A small Nuxt 3 app used by Sauces tests and evals as an existing `web-vue` project (Nuxt variant).

- Components: auto-imported SFCs in `components/{Button,TextField,Card}.vue` (`<script setup lang="ts">`, scoped styles).
- Tokens: CSS custom properties in `assets/css/tokens.css`, loaded through `css` in `nuxt.config.ts`.
- i18n: `@nuxtjs/i18n`, locales configured in `nuxt.config.ts`, catalogs in `i18n/locales/{en,ar}.json`. Arabic is right-to-left; `app.vue` sets `<html lang dir>` from `useLocaleHead()`.
- Routes: file-based in `pages/` (`pages/index.vue`).

Scripts: `npm run build`, `npm run typecheck`, `npm run dev`.

Deliberate gap (Sauces should not copy it): `components/Card.vue` has one `margin-left`.
