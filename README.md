<div align="center">

<img src=".claude-plugin/icon.png" alt="Sauces" width="120" height="120" />

# Sauces

**Your designer sent PNGs. Your app has years of habits.<br/>Sauces makes them get along.**

*We make the sauce; you make the sandwich.*

[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white)](https://code.claude.com/docs/en/plugins)
[![CI](https://github.com/siifii/sauces/actions/workflows/ci.yml/badge.svg)](https://github.com/siifii/sauces/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.8.1-orange)](.claude-plugin/plugin.json)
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

[Install](#install) · [How it works](#how-it-works) · [No design yet?](#no-design-yet) · [What you get](#what-you-get) · [Commands](#commands) · [Platforms](#platforms) · [FAQ](#faq)

</div>

---

<p align="center"><img src="assets/demo.gif" alt="Sauces: design in, built screen, scored against the design, every width and right-to-left, then a report" width="720" /></p>

<p align="center"><sub>A real run on the Next.js sample. Open the <a href="https://siifii.github.io/sauces/demo/report.html">sample report</a> and drag the divider yourself.</sub></p>

The designer drops PNGs in chat. Someone rebuilds them by hand, guesses the spacing, hard-codes the strings, forgets Arabic, and QA finds the rest.

**Sauces is a [Claude Code](https://code.claude.com) plugin that does that job properly.** It reads your project first, builds the screens with *your* components, theme, architecture and translation files, then renders every state, scores it against the design and fixes what's off.

```text
/sauces:cook ./designs/login.png
```

<p align="center"><img src="assets/design-vs-built.png" alt="Login screen: the design next to what Sauces built, default and error states" width="900" /></p>

<p align="center"><sub>Design vs. build from the Vite React sample. Every recorded web run scores 97.5 or higher.</sub></p>

## Install

```bash
claude plugin marketplace add siifii/sauces && claude plugin install sauces@sauces
```

Turn on auto-update: `/plugin` → **Marketplaces** → `sauces`. Or update by hand: `claude plugin marketplace update sauces && claude plugin update sauces@sauces`. Sauces sets up its own Python helpers on the first run (in `~/.sauces-venv`, your system Python stays untouched).

## How it works

```mermaid
flowchart LR
    A[Figma · PNG · PDF<br/>SVG · tokens] --> B(Ingest)
    B --> C(Scan your project)
    C --> D(Plan)
    D --> E{You approve}
    E --> F(Build)
    F --> G{You pick}
    G --> V[Verify & fix]
    G --> R[Report]
    G --> GU[Guide & demo]
    G --> T[UI tests]
```

| Step | What happens |
|---|---|
| **Ingest** | Reads designs into screens, states, tokens and assets. Asks once for what images can't tell: exact colors, corner radius, fonts, and every icon by name. |
| **Scan** | Learns your platform, architecture, theme, components, languages, and your own `AGENTS.md`, `CLAUDE.md` and project skills. |
| **Plan** | Reuse, extend, new, or token: decided per element. Writes nothing until you approve. |
| **Build** | Tokens → assets → atoms → molecules → organisms → screens. Localized and accessible. |
| **Verify** | Renders each state, scores it from 0 to 100 against the design, fixes and re-renders (3 rounds max), then checks right-to-left. |
| **Report** | One HTML file: drag-to-compare, component graph, reuse stats, design audit. |
| **Guide · Demo** | A component cheat sheet for your team and AI agents, plus a dev-only gallery. |
| **Tests** | Screenshot, flow and accessibility tests with your own test tools. |

Stop anytime and run the same command again to resume. If nothing changed, it does nothing.

## Use it

```text
/sauces:cook https://figma.com/design/…  ./designs/  ./flow.pdf  ./brand.tokens.json
```

| Add | To |
|---|---|
| `--lite` | Get a cheaper first pass |
| `--screens settings,profile` | Build more screens from a big flow later |
| `--with verify,report` | Pick extras up front (`all`, `none`) |
| `--design-system` | Build a component library instead of screens |

**Figma?** Pass the link. If the Figma server isn't connected, Sauces offers to connect it and runs the command only if you say yes. You can also paste CSS from Dev Mode, and Sauces saves its colors, fonts and radii as design facts.

## No design yet?

`/sauces:design` runs a real design session:

1. **Gets to know you.** Quick (5 questions) or deep: audience, feeling, colors you love and hate, voice.
2. **Shows three real directions.** Each with its own layout, type and color, rendered in your browser.
3. **Kills the AI look.** Rejects gradient text, default purple, neon glows, emoji icons and unreadable colors before you see them. Right-to-left too.
4. **Revises with you** until you approve one.
5. **Builds the winner** into your project, or a fresh one.

## What you get

| | |
|---|---|
| **Your code style** | Reuses your components, extends them with optional parameters, never overwrites them silently. |
| **Every string localized** | Real string catalogs in every language you ship, keys reused, RTL rendered and checked. `/sauces:translate ar fr` fills the gaps. |
| **See the match yourself** | Drag, fade or blink between design and build. Numbered markers explain every remaining difference. |
| **A design review** | Flags low contrast, tiny tap targets and near-duplicate colors, with the guideline behind each. |
| **Tests that guard it** | Screenshot tests lock in screens that passed verify. Flow and accessibility tests on all nine platforms. |

## Commands

| Command | Does |
|---|---|
| `/sauces:cook <sources…>` | Everything, with resume |
| `/sauces:design [--quick\|--deep]` | Design session, then build |
| `/sauces:ingest` · `scan-project` · `plan` · `build` | One step at a time |
| `/sauces:verify` · `report` | Score and fix · HTML report |
| `/sauces:guide [guide] [demo]` | Component guide · gallery |
| `/sauces:tests [screenshots] [flows] [a11y]` | UI tests |
| `/sauces:translate [locale…]` | Fill translation TODOs for review |
| `/sauces:scaffold [platform]` | New project in an empty folder |

## Platforms

| Platform | UI | Verified with |
|---|---|---|
| Flutter | Widgets · BLoC, Riverpod, Provider | Flutter rendering |
| Android | Jetpack Compose · MVVM/MVI, Hilt/Koin | Screenshot runner or device |
| iOS | SwiftUI · MVVM/TCA | Snapshots or Xcode UI tests |
| Compose Multiplatform | Compose in `commonMain` | Mobile host capture |
| React Native | Expo or bare | Maestro, Detox or device |
| React | Next.js or Vite | Playwright, every designed width |
| Vue | Vue 3 / Nuxt 3 | Playwright, every designed width |
| Svelte | Svelte 5 / SvelteKit | Playwright, every designed width |
| HTML | Static, Eleventy, Astro | Playwright, every designed width |

You need your platform's usual toolchain. PDFs need `pdftoppm`. If Sauces can't render on your machine, verify hands you a checklist instead of a score.

## Settings & privacy

Everything lives in `.sauces/` in your project, kept out of git automatically. Stricter verify: `.sauces/config.json` → `{ "fidelity_threshold": 95, "pseudo_locale": true }`.

Sauces bundles no MCP server and sends nothing anywhere by itself. Figma data only flows through a server you connected.

## Status

Alpha (v0.8), moving fast. See the [changelog](CHANGELOG.md). Web and Flutter have had the most use; native mobile end-to-end runs are newer, so expect rough edges. [Open an issue](https://github.com/siifii/sauces/issues) if something breaks.

## FAQ

- **Will it overwrite my components?** No. Reuse, extend or wrap, and it asks when none fit.
- **Do I need Figma?** No. Screenshots, PDFs, SVGs and token files work alone.
- **My project isn't "best practice".** Fine. Sauces follows what you have; changes are suggestions, default "keep".
- **No design at all?** `/sauces:design`.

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
