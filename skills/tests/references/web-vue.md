# UI tests: Web (Vue)

## Screenshots
Same as `web-react.md`: Playwright `toHaveScreenshot()` (or the project's existing visual runner), with the Vite or Nuxt dev/preview server in `webServer`. Nuxt projects with `@nuxt/test-utils` can use its Playwright integration (`@nuxt/test-utils/playwright`) when it is set up.

## Flows
- Vue Test Utils or `@testing-library/vue` with Vitest, whichever the project uses: `mount(Screen, { global: { plugins: [i18n, pinia, router] } })`, `await wrapper.find(…).setValue('…')`, `await wrapper.find('button').trigger('click')`; Testing Library: `screen.getByRole('button', { name: t('…') })` with `user-event`.
- Pinia: `createTestingPinia()` from `@pinia/testing` when the project has it, with the seeded store state.
- Nuxt: `mountSuspended` from `@nuxt/test-utils/runtime` for components that need Nuxt context.
- Strings through the project's `vue-i18n` instance (`i18n.global.t('…')`).

## Accessibility
Same as `web-react.md`: `@axe-core/playwright` in browser tests, `vitest-axe` in unit tests when present, 24×24 CSS px targets, 200% root font size without overflow, `dir="rtl"`.

## Run
`npx vitest run <path>`; `npx playwright test`.
