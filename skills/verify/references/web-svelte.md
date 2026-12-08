# Verify web-svelte

Follow `web-capture.md` in this folder for the runner, seeding order, capture settings, clip rule, RTL pass and keyboard check. This file adds what is specific to Svelte and SvelteKit projects.

## Render test
Seed each state through props on the presentational `<Screen>View` component: an existing Storybook story first, then an existing fixture route, then a dev-only fixture. SvelteKit: a fixture route `src/routes/__sauces/[screen]/+page.svelte` that reads `?state=` from `page.url.searchParams` (`$app/state`; `$app/stores` on older SvelteKit), maps the screen param to its view and renders it with the state's props; guard it so it 404s outside development (`error(404)` from `@sveltejs/kit` in a `+page.ts` / `+page.server.ts` `load` unless `dev` from `$app/environment`). Vite: the app entry checks `?sauces=<screen>` before mounting and, when it is set (and `import.meta.env.DEV` is true), mounts the view with `mount(ScreenView, { target, props: { ...state } })` instead of `App`, so the production build never reaches that branch. Read the view's props and the project's providers (Paraglide or `svelte-i18n` setup, context, router) so the fixture wraps the view exactly as the app does. Give each state a readiness selector (a role or test id only that state shows). A Testing Library render is never a capture.

## Run
Start the dev server with the lockfile's package manager (`npm run dev`, `pnpm dev`, …; `vite dev` under the hood for SvelteKit and Vite) on a free port and wait until it answers, or use the running Storybook. Capture every state of every `<screen>@<width>` screen with `capture.cjs`, the project's Playwright when installed, else the pinned `npx` command. Stop the server when done. If the app does not start or a fixture page cannot be added under the approved plan, record the reason and use the manual checklist without a score.

## Cleanup
Record each generated fixture with `sauces_state.py add-files generated`. After capture, remove `src/routes/__sauces/` and any `?sauces=` branch you added unless the approved plan keeps them, and remove files the dev server created (`.svelte-kit/` is the project's own generated output: leave it when it already existed or is gitignored). Compare `git status --porcelain --untracked-files=all` before and after, as `web-capture.md` says, and name every file you removed in the summary.

## Fix
Apply fixes through the build reference (`skills/build/references/web-svelte.md`): tokens, logical properties and the project's breakpoints, never inline pixel values to match a frame.
