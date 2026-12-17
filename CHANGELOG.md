# Changelog

All notable changes to Sauces. Versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.9.2] - 2026-12-17

### Fixed
- Copilot's agents in `com.github.copilot/agents/` are now real files instead of symlinks, so they load on Windows, where a default Git clone doesn't create symlinks. `agents/` stays the source: a GitHub Actions job runs `scripts/dev/sync_copilot_agents.py` on every push to main and commits fresh copies, and a test fails if they drift.

## [0.9.1] - 2026-12-15

### Added
- A root `plugin.json` in the portable Agent Plugins 1.0 format, as GitHub's awesome-copilot listing requires. Copilot loads Sauces' three agents from `com.github.copilot/agents/`. Claude Code, Codex and Antigravity keep their own manifests.

## [0.9.0] - 2026-12-14

### Added
- Sauces runs in more agents than Claude Code. One repo installs in **GitHub Copilot CLI** (`copilot plugin marketplace add siifii/sauces && copilot plugin install sauces@sauces`), **OpenAI Codex** (`.codex-plugin/plugin.json` plus a marketplace in `.agents/plugins/marketplace.json`), **Google Antigravity** (`.antigravity-plugin/plugin.json`) and **Gemini CLI** (`gemini-extension.json` plus `/sauces:*` commands in `commands/sauces/`). All of them use the same skills, scripts and `.sauces/` state.

### Changed
- Every skill and agent says where the plugin root is (two folders above a `SKILL.md`, one above an agent file), so agents that leave `${CLAUDE_PLUGIN_ROOT}` as text still find Sauces' scripts and references.
- Outside Claude Code, cook's Python check uses `~/.sauces-venv/bin/python3` directly instead of asking for a restart. Verify follows the fidelity-checker instructions inline when the agent can't run subagents.

## [0.8.1] - 2026-12-13

### Added
- `tests` extra and `/sauces:tests [screenshots] [flows] [a11y]`: optional UI tests for the built screens on all nine platforms, with the project's own tooling. Screenshot tests lock in only the states that passed verify (Roborazzi/Paparazzi, swift-snapshot-testing, Flutter goldens, Playwright), recorded and checked twice for stability. Flow tests tap through what the design shows without faking behavior. Accessibility checks cover labels, touch targets, 200% text, contrast and right-to-left, and fix failures in code Sauces built. New test libraries are added only after the person says yes, never in eval mode. Platform details in `skills/tests/references/<platform-id>.md`.

## [0.8.0] - 2026-12-13

### Added
- Connect Figma: a Figma link without a Figma MCP server now gets an offer to add the official server (for all projects or just this one). Sauces runs `claude mcp add` only after you say yes, never in eval mode, and never ships or edits any MCP config. It spots a server that is configured but not loaded, and tells "not signed in" apart from other Figma errors.
- Icons and images, asked once by name: after every screen is read, ingest lists each icon, logo and illustration with the screens it appears on, and asks for the real files in one message. Files are matched by name, tagged in the layouts and used by plan instead of icon-set stand-ins. Answers live in `.sauces/asset-inventory.json`; later runs ask only about new names.
- Pasted CSS counts as design facts: CSS copied from Figma Dev Mode (`color: var(--Text-text-display, #1F2A37)`, font size, line height, letter spacing, `border-radius`) is saved to `.sauces/design-facts.json` with its variable names as roles.
- Project guides: scan records the project's own UI instructions (`AGENTS.md`, `CLAUDE.md`, Copilot and Cursor rules, project skills in `.claude/skills/`). Plan and build follow them, and they win over Sauces' own platform defaults.

### Changed
- Design facts ask for corner radii, font weights and an optional type scale, and take colors in any exact form (hex, RGB, HSL, a theme file, a brand guide). They are also asked when a Figma link couldn't be read and you chose not to connect it.
- Font files can come as a folder or a `.zip`: only the weights the design uses are kept, with their license.
- Cook treats words in its arguments that aren't paths as a note instead of failing, and finds the folder behind an image pasted into the chat (after asking).
- Ingest skips section covers and multi-frame boards instead of turning them into screens, and asks for frame exports.

## [0.7.1] - 2026-12-08

### Changed
- Verify spends far fewer tokens: `visual_diff.py --crops` writes `crops.png` (each differing region, design beside render, numbered), and the fidelity-checker reads that one small image instead of the render, the reference and the heatmap. The fidelity-checker runs on Sonnet.
- Verify writes only the files it names (no extra locale or theme renders), always deletes `_render/`, keeps only the final round when the report wasn't chosen, and runs the explain-only pass only for the report.

### Fixed
- `.sauces/` no longer shows up in `git status`: Sauces writes `.sauces/.gitignore` (ignoring the whole folder) the first time it runs, without editing the project's `.gitignore`. Opt out with `.sauces/.gitignore-off`.

## [0.7.0] - 2026-12-08

### Added
- Design facts: with image-only designs (no Figma, tokens or design session), ingest asks once for what images can't tell: a Figma link, the brand colors, the font names, whether the design or the app's theme wins, and the real icons and logo; and asks for 2×/3× exports when the images are 1×. Answers go to `.sauces/design-facts.json` and flow into the manifest (`origin: "provided"`), the plan's brand-color question and build. New `skills/ingest/references/design-facts.md`.
- Verify blockers: when states stay under the threshold for reasons only the person can unblock (a missing font, a kept theme value, a size built into their own component, stand-in icons), verify asks before finishing, applies what they choose and re-scores. It never calls a run with states under the threshold done. New `skills/verify/references/blockers.md`.

### Changed
- Verify corrects values inside a theme change the person approved, instead of treating them as untouchable.
- Plan extends a kept component with a parameter (default unchanged) when the design differs in something built into it, such as a button's height, instead of leaving the difference as a note.
- Previews read the string catalog like the rest of the code; build uses the fonts and assets the person provided and never falls back to a system font silently.

### Fixed
- `lint_generated.py` now catches copy passed to custom components through copy-like named arguments (`text =`, `title =`, `titleFirstLine =`, `message =`, `label:`, `hint:` …) on Compose, Compose Multiplatform and Flutter, previews included. Before, only `Text()` and a few Flutter argument names were checked, so English preview copy slipped through.

## [0.6.0] - 2026-12-08

### Added
- Brand-color question at the plan gate: when the design's colors won't render exactly in the project's theme, plan asks first whether to match the design **exactly** (pin the theme to the design colors, app-wide) or keep the **theme**, with a table of every color that would change and by how much. Colors read from PNG/JPG pixels are flagged as approximate, and the person can send the real values (hex codes, Figma color styles, a logo SVG). A plain "approve" no longer skips the question. New `brand_colors` field in `plan-schema.json` and `skills/plan/references/brand-colors.md`.
- The design session always asks whether the person already has brand colors and whether to match them exactly; exact colors are locked in every direction (`exact`/`source` in `identity-schema.json`).
- `extract_palette.py` reads `.svg` files: colors come out exactly as written, with no clustering.
- Opt-in extras: after build, cook asks which extras to run (verify full or quick, report, guide, demo) instead of always running verify and report, and records skipped stages so a resume doesn't run them. Skip the question with `--with <list>` (`all`, `none`). New `sauces_state.py skip` command and `skills/cook/references/extras.md`.
- `/sauces:guide`: writes `docs/ui-components.md` (cheat sheet, usage rules, a real example per component, tokens) and points existing `AGENTS.md`, `CLAUDE.md`, Copilot and Cursor instructions at it, so people and AI agents reuse the components. `/sauces:guide demo` adds a dev-only component gallery per platform.
- Install in one terminal line, and README steps to turn on auto-update for the `sauces` marketplace.
- Version notice: `/sauces:cook` and `/sauces:design` start by printing the installed version and, at most once a day, say when a newer release is out and how to update (`scripts/version_check.py`, stdlib only, reads the repo's public tags).
- Screen picking: with more than three screens, ingest asks which to build now. The others are kept with `deferred: true` (references only, no analysis) and `/sauces:cook --screens <ids|all>` brings them in later as an update.
- Layout cache: ingest keeps each analyzed layout under `.sauces/layout-cache/` by image hash and never analyzes the same image twice.

### Changed
- `design-analyst` runs on Sonnet and takes one screen with all its states: it analyzes the first state in full and the others only where `visual_diff.py` finds differences. Ingest dispatches one agent per screen instead of one per state.
- The plan approval message is short: brand colors, a one-line summary, every change to existing code, dependencies and the choice ids. Everything else stays in `.sauces/plan.md`.
- `/sauces:design` first asks whether a design already exists anywhere, before writing any file, and hands it to cook.
- Cook never adds output nobody asked for (demo screens, usage docs, cheat sheets, READMEs, summary files) outside the chosen extras.

### Fixed
- Multi-color logos and illustrations keep their own fills on every platform; only single-color icons are tinted.

## [0.5.0] - 2026-12-06

### Added
- `web-svelte` platform: Svelte 5 (runes, snippets, scoped styles) on SvelteKit or Vite, with a single-file-component linter (`lint_generated.py --platform web-svelte`), four skill references (scan-project, scaffold, build, verify) and two example targets (`web-svelte-vite`, `web-svelte-kit`).
- First-run setup: `/sauces:cook` checks for Pillow and numpy and offers to install them in `~/.sauces-venv` (never the system Python). A SessionStart hook (`hooks/hooks.json`, `scripts/session_env.py`) puts that folder on PATH in every later session.
- W3C Design Tokens (DTCG `.tokens.json` / `.tokens`) support in `ingest` via stdlib-only `scripts/parse_dtcg.py` (colors, sRGB objects, aliases with cycle detection, `px`/`rem` spacing & radii, typography composites, and dark-mode `$extensions`), with `origin: "dtcg"` provenance in `manifest-schema.json` and `.sauces/report.html`.
- Rendered-DOM accessibility checks (`missing_names`, `low_contrast`, `focus_not_visible`) in Playwright web verification (`skills/verify/references/web-capture.md`).
- CSF3 Storybook story guidance (`*.stories.tsx` / `*.stories.ts`) in `web-react` and `web-vue` build references when Storybook is already present.
- Contributor check script (`scripts/dev/check.sh`) and GitHub issue templates (`.github/ISSUE_TEMPLATE/`).
- **Design vs built compare view.** The report opens (under the summary) with one viewer per rendered state: slide a divider between the design and the build, fade one over the other, blink between them, or see the difference heatmap. A slider steps through the fix rounds with each round's score, and numbered markers sit on the areas that differ, each with a sentence saying what it is and whether it was fixed or left. It works without JavaScript (stacked images) and makes no network request. `report_render.py --compare-width` sets the image width (default 720).
- `visual_diff.py` writes `regions` to `score.json`: up to 8 numbered boxes around the areas that differ, measured from the pixels.
- `verify` saves `differences` per state in `summary.json` (round, regions, one plain sentence, `fixed` / `left` / `rejected`), and the fidelity-checker names the measured regions instead of estimating positions. After the fix loop one explain-only pass covers the final round; `--lite` skips it.

### Changed
- The report's Fidelity section links to the compare view instead of repeating the design, built and difference images.
- Plugin directory: CI publishes a plugin-only build to the `directory` branch (`scripts/dev/build_directory.py`). The icon moved to `.claude-plugin/icon.png`.
- Marketplace and plugin descriptions list every platform and the design session; author shown as "Kareem Alsaifi".
- `/sauces:design` looks for design files already in the project (Figma files and links, PDFs, SVGs, screen screenshots) before interviewing, and offers to build from them instead.
- When someone answers the interview with features ("a daily report", "a notification at pickup"), the design session saves them in `answers.features`, works the ones that belong on the current screen into it, and offers the rest as next screens (`--screens`) at hand-off.
- The design session saves the platform answer as scaffold IDs (`["flutter"]`), so scaffold preselects it without guessing from the person's words.

## [0.4.0] - 2026-12-01

### Added
- **`/sauces:design`, a design session for people with no design.** Quick or deep identity interview, three distinct screen directions cited to the person's words, feedback rounds until approval, an RTL render, then the approved screens and identity go through the normal pipeline. Only runs when there is no design.
- `scripts/design_check.py` flags generic-AI design tells (gradient text, indigo/violet gradients, colored glows, glass everywhere, emoji, tracked uppercase, all-pill, looping animation, lorem ipsum), low contrast with the nearest passing shade, small targets, and directions that are the same tokens or the same layout.
- Identity schema (`skills/design/references/identity-schema.json`); ingest takes session tokens and text exactly; build applies the voice and fonts; the report gets an Identity section.
- `eval.py --design-session BRIEF_DIR` and a `design` column; sample brief `examples/briefs/bakery`. Recorded baseline: design session → `web-vue`, PASS (fidelity 97.8, design check clean).
- `check_json.py` supports `minLength`, `minItems` and `maxItems`.

## [0.3.0] - 2026-12-01

### Added
- **`web-vue` platform.** Vue 3 on Vite, and Nuxt 3 (detected, or scaffolded with `/sauces:scaffold vue --nuxt`). `<script setup lang="ts">` components with typed props, emits and slots, scoped styles with logical properties, vue-i18n or @nuxtjs/i18n catalogs. Scan, scaffold, build and verify references.
- `lint_generated.py --platform web-vue` lints `.vue` files: the template through the markup linter (bound `:for`/`:id` label pairs and bound `:aria-label` count as labelled), class and style bindings, the script and style blocks.
- Eval and schemas accept `web-vue`. Fixtures `web-vue-vite` and `web-vue-nuxt`, built in the `web` test suite. Recorded Vue baseline: 3/3 PASS (fidelity 97.7–98.0).
- Build references for every platform keep always-left-to-right values (email, URL, phone, password, codes) left to right inside right-to-left layouts.

### Fixed
- The web-vue build reference no longer suggests a `// TODO` comment inside a JSON catalog (invalid JSON); untranslated keys go in `.sauces/todos.json`.

## [0.2.0] - 2026-11-27

### Added
- **Web platforms.** `web-react` (React 19 with Next.js App/Pages Router or Vite; Tailwind v3/v4, CSS Modules, CSS-in-JS; next-intl, react-i18next) and `web-html` (plain HTML/CSS/JS, Eleventy, Astro; custom elements in light DOM). Each has scan, scaffold, build and verify references.
- **Responsive designs.** Frames of one screen at several widths become `<screen>@<width>` screens; plan maps them to the project's breakpoints; verify scores every designed width and lists other widths as "not designed, not verified".
- **Playwright verify for the web**, pinned (1.61.1), with no `package.json` added to static sites. Captures are clipped to the design frame; a keyboard (Tab) reachability check is reported.
- **Web lint rules** in `lint_generated.py`: hard-coded colors and strings, physical directions (CSS, style objects, Tailwind utilities in class contexts), basic accessibility, inline styles and unclosed tags (stdlib HTML parser).
- `/sauces:scaffold react` (Vite, `--next` for Next.js) and `/sauces:scaffold html` (no build step).
- Sample design `examples/designs/login-web` (phone and desktop frames) and fixtures `web-react-vite`, `web-react-next`, `web-html`.
- Report: a Breakpoints table for web runs. Demo GIF and a hosted sample report.
- Eval: web platforms, per-breakpoint fidelity, and a recorded web baseline (5/5 PASS).

### Fixed
- Mobile workflow repairs from live runs: SwiftUI safe-area handling, the Compose Multiplatform iOS launch crash, right-to-left fallbacks for untranslated strings, Expo Android capture without Expo Go.
- `check_json.py` supports `if`/`then`/`else`.
- Eval no longer lints web build output (`dist/`, `.next/`, ...).

## [0.1.0] - 2026-11-26

### Added
- The pipeline: ingest, scan-project, plan (approval gate), build, verify, report, and `cook` to run it end to end with resume.
- Platforms: Flutter, Android Jetpack Compose, SwiftUI, Compose Multiplatform, React Native (Expo or bare).
- Follow, advise and create modes; design-system structure choice; design audit with cited guidelines.
- Localization and right-to-left as first-class: strings in the project's catalogs in every locale, RTL renders checked.
- Visual verification scored 0-100 with up to three fix rounds, and a self-contained HTML report.

[Unreleased]: https://github.com/siifii/sauces/compare/v0.7.1...HEAD
[0.7.1]: https://github.com/siifii/sauces/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/siifii/sauces/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/siifii/sauces/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/siifii/sauces/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/siifii/sauces/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/siifii/sauces/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/siifii/sauces/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/siifii/sauces/releases/tag/v0.1.0
