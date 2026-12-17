# Verify web-vue

Follow `web-capture.md` in this folder for the runner, seeding order, capture settings, clip rule, RTL pass and keyboard check. This file adds what is specific to Vue and Nuxt projects.

## Render test
Seed each state through props on the presentational `<Screen>View` component: an existing Storybook story first, then an existing fixture route, then a dev-only fixture. Vite: an extra HTML entry (`sauces-fixtures.html`) mounting the view with `createApp(ScreenView, { ...state }).mount(...)`, left out of `vite.config.ts` `build.rollupOptions.input` so the production build ignores it. Nuxt: a fixture route under `pages/sauces-fixtures/<screen>.vue` guarded with `definePageMeta` (or a server check) so it 404s outside development. Read the view's props and the project's plugins (i18n, Pinia, router) so the fixture wraps the view exactly as the app does. Give each state a readiness selector (a role or test id only that state shows). A Vue Test Utils mount is never a capture.

## Run
Start the dev server with the lockfile's package manager (`npm run dev`, `pnpm dev`, …; `nuxt dev` under the hood for Nuxt, `vite` for a Vite app) on a free port and wait until it answers, or use the running Storybook. Capture every state of every `<screen>@<width>` screen with `capture.cjs`, the project's Playwright when installed, else the pinned `npx` command. Stop the server when done. If the app does not start or a fixture page cannot be added under the approved plan, record the reason and use the manual checklist without a score.

## Fix
Apply fixes through the build reference (`skills/build/references/web-vue.md`): tokens, logical properties and the project's breakpoints, never inline pixel values to match a frame.
