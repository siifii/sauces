# UI tests: Web (React)

## Screenshots
- Existing tooling first: Playwright (`@playwright/test` + `playwright.config.*`), the Storybook test runner, or Vitest browser mode screenshots when configured.
- None: suggest **Playwright** (`@playwright/test` as a dev dependency, plus browser downloads). Add a `webServer` entry that starts the project's dev or preview script only if the config has none.
- Test: open each screen state the way verify did (a route with seeded data, or the story), then `await expect(page).toHaveScreenshot('<screen>--<state>.png')`. Fixed `viewport` matched to the reference, `reducedMotion: 'reduce'`, fonts loaded (`await page.evaluate(() => document.fonts.ready)`), mocked network with `page.route`.
- Record: `npx playwright test <file> --update-snapshots`; compare: `npx playwright test <file>`. Baselines go into `<file>-snapshots/` and are per browser and OS.

## Flows
- Testing Library with the project's runner (Vitest or Jest): `render(<Screen/>)` inside its providers (router, i18n, store, query client), `screen.getByRole('button', { name: t('…') })`, `@testing-library/user-event` (`await user.type`, `await user.click`), `expect(…).toBeInTheDocument()` with `@testing-library/jest-dom`.
- Next.js App Router: test client components directly; server components and routes through Playwright.

## Accessibility
- With Playwright: `@axe-core/playwright` (`await new AxeBuilder({ page }).analyze()`, expect no violations at `wcag2a`, `wcag2aa`, `wcag22aa`). In unit tests: `vitest-axe` or `jest-axe` when present. Both are new dev dependencies when missing: ask.
- Touch targets: 24×24 CSS px minimum (WCAG 2.2 AA; axe's `target-size` rule).
- Large text: set `document.documentElement.style.fontSize = '200%'` and assert no element overflows its box (`scrollWidth <= clientWidth` on text containers).
- RTL: `dir="rtl"` with the RTL locale.

## Run
The project's test script for unit tests; `npx playwright test` for browser tests.
