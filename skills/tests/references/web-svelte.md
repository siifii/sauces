# UI tests: Web (Svelte)

## Screenshots
Same as `web-react.md`: Playwright `toHaveScreenshot()` (or the project's existing visual runner), with the Vite or SvelteKit dev/preview server in `webServer`. SvelteKit's own Playwright setup (`tests/` with `playwright.config.ts`) is reused when present.

## Flows
- `@testing-library/svelte` with Vitest: `render(Screen, { props: { … } })` (Svelte 5 runes components take props the same way), `screen.getByRole('button', { name: m.…() })` with Paraglide messages or `$t('…')` from svelte-i18n, `@testing-library/user-event` for typing and clicks, `@testing-library/jest-dom` matchers.
- Component tests need the browser-like environment the project already configures (`jsdom` or `happy-dom`, Svelte's Vite plugin with `resolve.conditions: ['browser']` in the test config); copy that setup, don't invent one.
- SvelteKit load functions and form actions are tested through Playwright, not mocked into components.

## Accessibility
Same as `web-react.md`: `@axe-core/playwright`, 24×24 CSS px targets, 200% root font size without overflow, `dir="rtl"`. Svelte's compiler already warns about some accessibility issues (`a11y_*`): `svelte-check` must report none in built files.

## Run
`npx vitest run <path>`; `npx playwright test`; `npx svelte-check`.
