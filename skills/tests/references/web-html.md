# UI tests: Web (static HTML, Eleventy, Astro)

## Screenshots
- Existing tooling first: Playwright or the project's visual runner.
- None: suggest **Playwright** (`@playwright/test` as a dev dependency). Plain HTML projects without `package.json` would need one created: say so, and ask. `webServer` serves the built site with the project's own command (Eleventy `--serve`, `astro preview`) or a static server it already uses.
- Each page state is a URL; states driven by script get a query parameter or fixture the page already supports, else only the default state is captured. Same determinism and record/compare commands as `web-react.md`.

## Flows
- Playwright page tests: `page.getByRole('button', { name })`, `page.getByLabel(…)`, `fill`, `click`, `expect(locator).toBeVisible()`. Text comes from the project's string files (the `data-i18n` dictionaries), read in the test, never typed in.
- Custom elements: wait for definition (`await page.waitForFunction(() => customElements.get('<tag>'))`) before interacting.
- Astro islands: test them in the browser like the rest; Astro's container API is for projects that already use it.

## Accessibility
Same as `web-react.md`: `@axe-core/playwright`, 24×24 CSS px targets, 200% root font size without overflow, `dir="rtl"` with the RTL dictionary.

## Run
`npx playwright test`.
