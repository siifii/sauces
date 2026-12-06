<div align="center">

<img src=".claude-plugin/icon.png" alt="Sauces" width="120" height="120" />

# Sauces

**Hand it a design. Get back screens that look like your own team wrote them.**

*We make the sauce; you make the sandwich.*

[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white)](https://code.claude.com/docs/en/plugins)
[![CI](https://github.com/siifii/sauces/actions/workflows/ci.yml/badge.svg)](https://github.com/siifii/sauces/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.4.0-orange)](.claude-plugin/plugin.json)
[![Status](https://img.shields.io/badge/status-alpha-yellow)](#status)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[![Flutter](https://img.shields.io/badge/Flutter-02569B?logo=flutter&logoColor=white)](#platforms)
[![Jetpack Compose](https://img.shields.io/badge/Jetpack_Compose-4285F4?logo=jetpackcompose&logoColor=white)](#platforms)
[![SwiftUI](https://img.shields.io/badge/SwiftUI-F05138?logo=swift&logoColor=white)](#platforms)
[![Compose Multiplatform](https://img.shields.io/badge/Compose_Multiplatform-7F52FF?logo=kotlin&logoColor=white)](#platforms)
[![React Native](https://img.shields.io/badge/React_Native-20232A?logo=react&logoColor=61DAFB)](#platforms)
[![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)](#platforms)
[![Next.js](https://img.shields.io/badge/Next.js-000000?logo=nextdotjs&logoColor=white)](#platforms)
[![Vue](https://img.shields.io/badge/Vue-35495E?logo=vuedotjs&logoColor=4FC08D)](#platforms)
[![Nuxt](https://img.shields.io/badge/Nuxt-002E3B?logo=nuxt&logoColor=00DC82)](#platforms)
[![Svelte](https://img.shields.io/badge/Svelte-FF3E00?logo=svelte&logoColor=white)](#platforms)
[![HTML/CSS](https://img.shields.io/badge/HTML%2FCSS-E34F26?logo=html5&logoColor=white)](#platforms)

[Install](#install) · [Use it](#use-it) · [No design yet?](#no-design-yet) · [What you get](#what-you-get) · [Commands](#commands) · [Platforms](#platforms) · [FAQ](#faq)

</div>

---

<p align="center"><img src="assets/demo.gif" alt="Sauces: design in, built screen, scored against the design, every width and right-to-left, then a report" width="720" /></p>

<p align="center"><sub>A real run on the Next.js sample app. Open the full <a href="https://siifii.github.io/sauces/demo/report.html">sample report</a> from a run on the Vite React sample and drag the divider between design and build yourself.</sub></p>

Sauces is a plugin for [Claude Code](https://code.claude.com). Give it a Figma link, a few screenshots, a PDF, some SVG icons or a design-tokens file, and it builds those screens inside the mobile app or website you already have.

Most design-to-code tools want a tidy Figma file and a brand-new app. Most teams have a codebase with years of habits in it and a designer who sent PNGs over chat. Sauces is built for that second case. It reads your project before it writes a line, so the new screens use your architecture, your theme, your components and your translation files. Then it renders every state, holds it up against the design, fixes what's off, and hands you a report you can open in any browser.

Nine platforms, one command:

```text
/sauces:cook ./designs/login.png
```

## Install

Inside Claude Code:

```text
/plugin marketplace add siifii/sauces
/plugin install sauces@sauces
```

Sauces needs Python 3 with Pillow and numpy for its image work. You don't have to set that up. The first `/sauces:cook` checks for them and, if they're missing, offers to install them into their own folder (`~/.sauces-venv`) so your system Python stays untouched. Restart Claude Code once after that; a session hook puts the folder on your PATH from then on. To do it yourself:

```bash
python3 -m venv ~/.sauces-venv && ~/.sauces-venv/bin/pip install pillow numpy
```

## Use it

Open Claude Code in your app's folder and run:

```text
/sauces:cook ./designs/login.png ./designs/login-error.png
```

Sources can be mixed in one call: `https://figma.com/design/...`, `./designs/*.png`, `./flow.pdf`, `./brand.tokens.json`. Point it at a folder and it picks up every design file inside.

Add `--lite` for a quicker, cheaper first pass (one width per web screen, one fix round, no determinism check).

Sauces stops once to show you the plan, and nothing is written until you approve it. If you stop halfway, run the same command again and it carries on from the last finished step. If nothing changed since the last run, it does nothing.

### No design yet?

Run `/sauces:design`. It works the way a designer would on a first call with a client. Pick a **quick** session (about five questions) or a **deep** one that starts with your brand: who it's for, the feeling you want, colors you love and hate, how you talk to people. If you mention features along the way ("a daily report", "a notification at pickup"), it fits the ones that belong on this screen and offers the rest as next screens.

You then get three directions that actually differ from each other, rendered as real screens in your browser, each one traced back to something you said. You give feedback, it revises, and you keep going until you approve one. Before you see any of them, a checker throws out the generic AI look (gradient text, the default purple, neon glows, emoji icons, pills on everything) along with hard-to-read colors and buttons too small to tap. If your app ships in Arabic or another right-to-left language, you see the screens that way too. The approved screens then go through the normal pipeline.

It only kicks in when there's no design. If you already have files in the project (Figma links, PDFs, SVGs, screenshots), it finds them and offers to build from those instead. It designs the app's look and voice, not logos or brand names.

## How it works

```text
ingest → scan → plan → (you approve) → build → verify → report
```

1. **Ingest** reads your design sources into screens, states, tokens and assets, with one reference image per state.
2. **Scan** profiles your project: platform, architecture, theme, existing components, languages.
3. **Plan** decides, for every piece of the design, whether to reuse a component you have, extend one, make a new one, or turn it into a token (a color, a spacing step, a font). It also suggests a design-system structure and lists the strings and dependencies it will add.
4. **Build** writes the code the way your project already writes code: tokens, assets, atoms, molecules, organisms, then screens. Every string is localized and every control is accessible.
5. **Verify** renders each state with your project's own test tooling and scores it from 0 to 100 against the design. Anything under the threshold gets fixed and re-rendered, up to three rounds. It also renders right-to-left.
6. **Report** writes `.sauces/report.html`, one self-contained file you can open or send to someone.

Sauces looks at your folder and picks how to behave:

| Your folder has | Sauces will |
|---|---|
| An app it supports (at the root or in a subfolder) | Follow your existing patterns. If it spots a best-practice gap it suggests a fix, but the default is to leave your code alone. |
| Nothing yet (a README, docs, dotfiles or designs) | Offer to create a new project with the platform's official tools, then build into it. |
| Several apps, or one it can't place | Ask which one to use. It won't guess. |

## What you get

### Code that fits in

Sauces never quietly overwrites your components. It reuses them, adds optional parameters, or wraps them, and when none of that works it asks. You see each of those decisions in the plan before any code exists. Icons become real project assets. If your web project already uses Storybook, new React and Vue components come with CSF3 stories.

### Every string translated, every layout mirrored

Localization is where Sauces does the most work. Each piece of text goes into your real string catalogs (Android `res/`, Flutter ARB files, Xcode catalogs, next-intl, vue-i18n, Paraglide and the rest) in every language you ship. Existing keys get reused instead of duplicated. Right-to-left layouts are rendered and checked, while emails, URLs, phone numbers and codes stay left to right where they should. Turn on the pseudo-locale and every screen also renders with accented text about 30% longer, which makes hard-coded and clipped strings jump out. When you're ready, `/sauces:translate ar fr` fills the missing translations and marks each one as machine-translated so a person reviews it.

### Proof that it matches

The report opens with a compare view for every rendered state. Slide a divider between the design and the build, fade one over the other, blink between them, or look at the difference heatmap. A slider walks through each fix round with its score. Numbered markers sit on the areas that still differ, each with one sentence saying what it is and whether it was fixed or left (and why). It works without JavaScript and makes no network requests.

For the web, verify uses Playwright in Chromium at every width you designed, so one responsive screen gets checked as a phone frame and a desktop frame. It also checks the rendered page for missing accessible names, low contrast and invisible focus, and reports whether everything is reachable with Tab. Widths you didn't design are listed as "not designed, not verified" rather than guessed at.

### A design audit

Sauces reviews the design itself for low contrast, tap targets that are too small and colors that are nearly the same, and says which guideline each finding comes from. You pick which ones to fix.

### The report

Besides the compare view, `.sauces/report.html` has a component graph, reuse stats, fidelity scores per state and width, localization status, the design audit, open TODOs, best practices for your platform and next steps. Runs that started from `/sauces:design` get an Identity section too.

Anything Sauces couldn't read shows up in the summary and the report. It never skips a file without telling you.

## Commands

`cook` runs the whole pipeline. Every step also has its own command:

| Command | What it does |
|---|---|
| `/sauces:cook <sources…>` | The whole thing, start to finish, with resume |
| `/sauces:design [--quick\|--deep]` | No design? Design it together first, then build it |
| `/sauces:ingest <sources…>` | Read the designs into `.sauces/manifest.json` |
| `/sauces:scan-project` | Profile your project into `.sauces/project-profile.json` |
| `/sauces:scaffold [flutter\|android\|ios\|kmp\|react-native\|react\|vue\|svelte\|html]` | Create a new project in an empty folder |
| `/sauces:plan` | Make the plan and wait for your OK |
| `/sauces:build` | Write the code from the approved plan |
| `/sauces:verify` | Render, score and fix (three rounds at most) |
| `/sauces:report` | Write `.sauces/report.html` |
| `/sauces:translate [locale…]` | Fill translation TODOs as machine translations marked for review |

## Platforms

| Platform | UI | Architectures it recognizes | How it checks the result | Scaffold name |
|---|---|---|---|---|
| Flutter | Widgets | BLoC/Cubit, Riverpod, Provider, feature-first folders | Flutter widget rendering | `flutter` |
| Android | Jetpack Compose | MVVM/MVI, Hilt/Koin, Material 3 | Screenshot runner or instrumentation | `android` |
| iOS | SwiftUI | MVVM/TCA, SPM modules | Snapshot runner or Xcode UI tests | `ios` |
| Compose Multiplatform | Compose in `commonMain` | Shared vs platform UI, expect/actual | Capture from a mobile host | `kmp` |
| React Native | Expo or bare | Expo Router, React Navigation, hooks, Zustand, Redux Toolkit | Maestro, Detox or device capture | `react-native` |
| Web: React (`web-react`) | Next.js (App or Pages Router) or Vite | Tailwind, CSS Modules, CSS-in-JS, next-intl, react-i18next | Playwright in Chromium, at every designed width | `react` |
| Web: Vue (`web-vue`) | Vue 3 on Vite, or Nuxt 3 | `<script setup>` SFCs, scoped styles, Pinia, vue-i18n, @nuxtjs/i18n | Playwright in Chromium, at every designed width | `vue` |
| Web: Svelte (`web-svelte`) | Svelte 5 on Vite, or SvelteKit | Runes, `.svelte` SFCs, scoped styles, Paraglide, svelte-i18n | Playwright in Chromium, at every designed width | `svelte` |
| Web: HTML (`web-html`) | Plain HTML/CSS/JS, Eleventy, Astro | Custom elements, CSS custom-property tokens, `data-i18n` | Playwright in Chromium, at every designed width | `html` |

Android XML Views and UIKit are recognized but not supported, and Sauces tells you so. Angular, Django/Rails/PHP templates and WordPress are recognized but not supported yet.

Where scaffold puts new projects:

- `react-native`: Expo in `react-native-app/` (add `--bare` for the Community CLI)
- `react`: Vite + React + TypeScript in `web-app/` (add `--next` for Next.js)
- `vue`: Vite + Vue + TypeScript in `web-vue/` (add `--nuxt` for Nuxt)
- `svelte`: Vite + Svelte + TypeScript in `web-svelte/` (add `--sveltekit` for SvelteKit)
- `html`: a static site with no build step in `web-html/`

You'll need the usual tools for your platform:

- Flutter needs the Flutter SDK.
- Android Compose needs the Android SDK, a JDK and the project's Gradle wrapper.
- SwiftUI needs Xcode on a Mac with an iOS simulator installed.
- Compose Multiplatform needs the Android and iOS toolchains for each host you want to build.
- React Native needs Node.js and your package manager, plus the native toolchains for native builds.
- Web needs Node.js. Verify uses Playwright with Chromium (about 150 MB the first time). Sauces asks before installing it, and a plain HTML site gets no `package.json`.
- PDF designs need `pdftoppm` (`brew install poppler` or `apt install poppler-utils`).

If Sauces can't render on your machine, verify gives you a checklist to go through by hand instead of a score.

## Design sources

| Source | What Sauces does with it |
|---|---|
| PNG, JPG, WebP screenshots | Reads layout, text, colors, spacing and components from the image |
| PDF | Rasterizes each page and reads it like a screenshot |
| SVG | Imports icons as real project assets |
| Figma link | Reads the file through a Figma server you connected (see below) |
| W3C design tokens (`.tokens.json`, `.tokens`) | Imports colors, spacing, radii, typography and dark-mode values, aliases included |

### Figma (optional)

You only need this for Figma links. Sauces doesn't ship a Figma connection and won't add one for you. If you want it, add the official Figma server yourself:

```bash
claude mcp add --transport http figma https://mcp.figma.com/mcp
```

or connect the Figma connector on claude.ai. Without it, Figma links are marked "unreadable" in the summary and report, and everything else works as usual.

## Settings

Sauces keeps all of its files in a `.sauces/` folder inside your project. To make verify stricter, put this in `.sauces/config.json`:

```json
{ "fidelity_threshold": 95, "pseudo_locale": true }
```

The default threshold is 90. `pseudo_locale` adds the stretched, accented render described above. You'll probably want `.sauces/verify/` (the rendered screenshots) in your `.gitignore`.

## Privacy

Sauces runs inside your Claude Code session. It doesn't bundle an MCP server and doesn't send your code or designs anywhere by itself. Figma data only goes through a Figma server you connected. When it scaffolds a project it uses the platform's official tools (like `flutter create` or `create-expo-app`), and those may download templates and packages.

## Status

Alpha. The latest release is v0.4; Svelte support, design-token import and the compare view are on `main` and go out with the next one. See the [changelog](CHANGELOG.md).

All nine platforms have scan, scaffold, build and verify. Flutter and the web platforms have had the most use, and the recorded web runs all pass at 97.5 or higher (numbers under Development). Full end-to-end runs on the native mobile platforms haven't been validated yet, so expect rough edges there. If something breaks, please [open an issue](https://github.com/siifii/sauces/issues).

Sauces isn't in the Claude plugin directory yet. Install it from this repo with the two commands above.

## FAQ

**Will it overwrite my components?**
No. It reuses them, extends them with optional parameters, or wraps them, and asks when none of that works. Every decision is in the plan before any code is written.

**Do I need Figma?**
No. Screenshots, PDFs, SVGs and token files work on their own.

**My project doesn't follow best practices. Is that a problem?**
No. Sauces follows what you have. Anything it would do differently shows up as a suggestion, and the default is "keep as is".

**I don't have a design at all.**
Run `/sauces:design`. You'll leave with approved screens built into a real project.

**Can I run just one step?**
Yes. Every step has its own command, and `cook` resumes from the last step that finished.

## Development

<details>
<summary>Repo layout, tests and evals</summary>

```text
.claude-plugin/   plugin.json, marketplace.json
agents/           design-analyst, component-builder, fidelity-checker
assets/           plugin icon and the README demo
docs/             public pages (the sample report, served by GitHub Pages)
examples/         designs/<design-id>/ and targets/<platform-id[-variant]>/
scripts/          Python 3 helpers (Pillow + numpy), including eval.py; dev/ for maintainers
skills/           one folder per skill: SKILL.md, references/, assets/
tests/            scripts/, skills/ and fixtures/ tests
```

```bash
python3 -m venv .venv && .venv/bin/pip install pillow numpy pytest
.venv/bin/python -m pytest -q            # default tests
.venv/bin/python -m pytest -m skill -v   # headless claude runs (slow, uses tokens)
claude plugin validate .
claude --plugin-dir .                    # try your local copy
```

**Evals** score full `cook` runs on the fixtures in `examples/targets/`:

```bash
.venv/bin/python scripts/eval.py --run --fixtures flutter-bloc,empty --out eval.md
```

`--run` copies each fixture to a temp folder, writes `.sauces/eval-approve` there so the plan is approved automatically (cook deletes the file when it's done), and calls `claude` once per fixture. That costs tokens, needs a network connection, and results change from run to run. Without `--run`, `eval.py --results <dir>` scores runs you already have. A row passes when the project builds, every state rendered, the generated code passes lint, and the default state scores at least 90. With `--run`, cook also has to exit successfully.

Latest web baseline (2026-11-27, design `examples/designs/login-web`, phone 390 px and desktop 1440 px). Fidelity is the lowest default-state score across both widths:

| Fixture | Mode | Builds | Rendered | Lint | Fidelity | Result |
|---|---|---|---|---|---|---|
| `web-react-vite` | follow | ✓ | ✓ | ✓ | 97.9 | PASS |
| `web-react-next` | follow | ✓ | ✓ | ✓ | 97.5 | PASS |
| `web-html` | follow | ✓ | ✓ | ✓ | 98.1 | PASS |
| `empty` → `web-react` | create | ✓ | ✓ | ✓ | 98.0 | PASS |
| `empty` → `web-html` | create | ✓ | ✓ | ✓ | 97.9 | PASS |

Vue baseline (2026-12-01, same design and widths):

| Fixture | Mode | Builds | Rendered | Lint | Fidelity | Result |
|---|---|---|---|---|---|---|
| `web-vue-vite` | follow | ✓ | ✓ | ✓ | 97.9 | PASS |
| `web-vue-nuxt` | follow | ✓ | ✓ | ✓ | 97.7 | PASS |
| `empty` → `web-vue` | create | ✓ | ✓ | ✓ | 98.0 | PASS |

Design-session baseline (2026-12-01, brief `examples/briefs/bakery`, no design given, phone 390 px):

| Fixture | Mode | Builds | Rendered | Lint | Fidelity | Design check | Result |
|---|---|---|---|---|---|---|---|
| `empty` → `/sauces:design` → `web-vue` | create | ✓ | ✓ | ✓ | 97.8 | ✓ | PASS |

In the React and HTML baseline, two runs needed a fix before passing, both now in main: verify result IDs didn't accept `@` (the Vite run), and eval linted Vite's `dist/` output (the create run). The `web-react-vite` and `empty → web-react` rows are re-scores of the same runs after those fixes. Mobile baselines aren't recorded here yet.

The default tests include a Flutter render check when Flutter and the fixture's dependencies are installed. Run `flutter pub get` in `examples/targets/flutter-bloc` to turn it on.

**Mobile checks.** The SDK-backed suite builds the fixtures and fresh starters for Android Compose, SwiftUI and Compose Multiplatform. It also type-checks and bundles Expo for both platforms, and checks that the bare React Native template creates both native hosts. To capture on a test device that's already booted (and reserved for this run), set `SAUCES_ANDROID_SERIAL` or `SAUCES_IOS_SIMULATOR`.

```bash
.venv/bin/pytest -m mobile
```

The live evaluator starts a fresh Claude Code pipeline. Run it once for each existing fixture, then once per platform with `--fixtures empty --create-platform <platform-id>`, using a new results folder each time. Add `--bare` to the React Native create run to test the Community CLI template. `--require-captures` requires passing, deterministic captures for every state, plus clean RTL captures when the profile says the app supports RTL.

```bash
.venv/bin/python scripts/eval.py --run --fixtures android-compose \
  --results /tmp/sauces-android-follow --builds-cmd './gradlew assembleDebug' --require-captures
.venv/bin/python scripts/eval.py --run --fixtures empty --create-platform react-native \
  --results /tmp/sauces-expo-create --builds-cmd 'npx expo export --platform android --platform ios' \
  --require-captures
```

**Web checks.** The `web` suite installs and builds the React, Vue and Svelte fixtures (`web-react-vite`, `web-react-next`, `web-vue-vite`, `web-vue-nuxt`, `web-svelte-vite`, `web-svelte-kit`), loads the `web-html` fixture in Chromium in both directions, and checks the capture script verify uses. It needs Node and a network connection for `npm ci`.

```bash
.venv/bin/pytest -m web
.venv/bin/python scripts/eval.py --run --fixtures web-react-vite --design examples/designs/login-web \
  --results /tmp/sauces-web-vite
.venv/bin/python scripts/eval.py --run --fixtures empty --create-platform web-html \
  --design examples/designs/login-web --results /tmp/sauces-web-html-create
.venv/bin/python scripts/eval.py --run --fixtures empty --create-platform web-vue \
  --design examples/designs/login-web --results /tmp/sauces-web-vue-create
```

Fixture results show that the sample code builds or renders. Live results show whether Sauces can scaffold or change it and match the design. A live run needs Claude usage credits, the platform SDKs and a working device or screenshot runner.

</details>

## Contributing

Issues and pull requests are welcome. Read [`CLAUDE.md`](https://github.com/siifii/sauces/blob/main/CLAUDE.md) for the rules the skills follow. Skills are written as instructions for Claude, so keep them that way. Run the tests and `claude plugin validate .` before you open a PR.

## License

[MIT](LICENSE) © 2026 Kareem Alsaifi
