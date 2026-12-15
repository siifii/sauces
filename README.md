<div align="center">

<img src=".claude-plugin/icon.png" alt="Sauces" width="120" height="120" />

# Sauces

**Your designer sent PNGs. Your app has years of habits.<br/>Sauces makes them get along.**

*We make the sauce; you make the sandwich.*

[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white)](#install)
[![GitHub Copilot plugin](https://img.shields.io/badge/GitHub_Copilot-plugin-000000?logo=githubcopilot&logoColor=white)](#install)
[![Codex plugin](https://img.shields.io/badge/Codex-plugin-412991?logo=openai&logoColor=white)](#install)
[![Antigravity plugin](https://img.shields.io/badge/Antigravity-plugin-4285F4?logo=google&logoColor=white)](#install)
[![CI](https://github.com/siifii/sauces/actions/workflows/ci.yml/badge.svg)](https://github.com/siifii/sauces/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.9.1-orange)](.claude-plugin/plugin.json)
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

[Three ways in](#three-ways-in) · [Install](#install) · [Design with you](#no-design-lets-design-it-together) · [Cook a design](#have-a-design-cook-it) · [How it works](#how-it-works) · [Platforms](#platforms) · [FAQ](#faq)

</div>

---

<p align="center"><img src="assets/demo.gif" alt="Sauces: design in, built screen, scored against the design, every width and right-to-left, then a report" width="720" /></p>

<p align="center"><sub>A real run on the Next.js sample. Open the <a href="https://siifii.github.io/sauces/demo/report.html">sample report</a> and drag the divider yourself.</sub></p>

The designer drops PNGs in chat. Someone rebuilds them by hand, guesses the spacing, hard-codes the strings, forgets the Arabic layout, and QA finds the rest.

**Sauces is a plugin for [Claude Code](https://code.claude.com), [GitHub Copilot](https://github.com/features/copilot), [OpenAI Codex](https://developers.openai.com/codex) and [Google Antigravity](https://antigravity.google) that does that job the way a senior engineer on your team would.** It reads your project first. It builds the screens with *your* components, *your* theme, *your* architecture and *your* translation files. Then it renders every state, scores it against the design, fixes what's off, and shows you the proof side by side.

No design yet? Sauces sits down with you like a designer on a first client call, works out your brand, shows you three real directions and builds the one you love.

<p align="center"><img src="assets/design-vs-built.png" alt="Login screen: the design next to what Sauces built, default and error states" width="900" /></p>

<p align="center"><sub>Design vs. build from the Vite React sample. Every recorded web run scores 97.5 or higher.</sub></p>

## Three ways in

| You have… | Run | You get |
|---|---|---|
| **A design** (Figma, PNGs, PDF, SVGs, tokens) | `/sauces:cook <design>` | The screens built into your app, verified against the design |
| **No design, just an idea** | `/sauces:design` | A design session with you, your brand, three directions, then the build |
| **No project at all** | either of the above | A new project from the platform's official tools, set up properly, then the build |

## Install

One repo, every agent you code with. Pick yours:

| Agent | Install | Then run |
|---|---|---|
| **Claude Code** | `claude plugin marketplace add siifii/sauces && claude plugin install sauces@sauces` | `/sauces:cook <design>` |
| **GitHub Copilot CLI** | `copilot plugin marketplace add siifii/sauces && copilot plugin install sauces@sauces` | `/sauces:cook <design>` |
| **OpenAI Codex** | `codex plugin marketplace add siifii/sauces && codex plugin add sauces@sauces` | `$sauces:cook <design>`, or just ask: "cook ./designs with sauces" |
| **Google Antigravity** | `agy plugin install https://github.com/siifii/sauces` | `/sauces:cook <design>` or `/cook <design>` |
| **Gemini CLI** (Code Assist Standard/Enterprise) | `gemini extensions install https://github.com/siifii/sauces` | `/sauces:cook <design>` |

Same twelve skills everywhere, same `.sauces/` folder in your project, same report. Start a job in one agent and finish it in another: Sauces resumes from `.sauces/state.json`.

**Claude Code:** turn on auto-update in `/plugin` → **Marketplaces** → `sauces`, or update by hand with `claude plugin marketplace update sauces && claude plugin update sauces@sauces`. **Elsewhere:** `copilot plugin update sauces@sauces`, `codex plugin marketplace upgrade sauces`, `gemini extensions update sauces`; in Antigravity, run the install command again.

Sauces sets up its own Python helpers on the first run, in `~/.sauces-venv`, so your system Python stays untouched.

<details>
<summary>What differs outside Claude Code</summary>

- **Helper agents.** In Claude Code, Sauces hands focused jobs (one component, one fidelity check) to its own small agents. Copilot runs them too. In Codex, Antigravity and Gemini CLI the main agent does that work itself, with the same instructions. Antigravity and Gemini CLI note that they skipped them; that's expected.
- **Python helpers.** Claude Code puts `~/.sauces-venv` on the path when a session starts. Other agents call `~/.sauces-venv/bin/python3` directly, so no restart is needed after the first setup.
- **Figma.** Any agent with a Figma MCP server connected can read Figma links. Without one, export PNGs or PDFs and pass those.

</details>

## No design? Let's design it together

Most tools stop when there's no design. Sauces starts a **design session** and treats it like a brand identity project with a client.

```mermaid
flowchart LR
    A[Get to know you<br/>and your brand] --> B[Your identity<br/>colors · type · voice]
    B --> C[3 real directions<br/>in your browser]
    C --> D{AI-look check}
    D --> E[Revise together]
    E --> F{You approve}
    F --> G[Built into<br/>your app]
```

1. **It gets to know you.** Pick **quick** (about five questions, ten minutes) or **deep**, which starts with your brand: who it's for, the feeling you want, colors you love and hate, how you talk to your customers. Share a logo, a brand guide or even a photo of your shop sign, and it pulls your real colors from it. Mention features along the way ("a daily report", "a notification at pickup") and it designs the ones that belong on this screen and saves the rest as your next screens.
2. **It builds your identity.** Colors with a role and a reason, light and dark. Fonts with a free license. An icon set. Your voice rules. Every choice traces back to something you said, written right next to it.
3. **It shows you three real directions.** Not mood boards: real screens, each with its own layout, type and color, rendered in your browser in a gallery you can flip through.
4. **It kills the AI look before you see it.** A checker rejects gradient text, the default purple, neon glows, emoji icons, pills on everything, unreadable colors and buttons too small to tap. Your brand colors stay exactly as you gave them.
5. **It revises with you.** "Warmer." "Rounder." "The colors of 1 with the shapes of 3." Every round is re-rendered and re-checked, until you say "that's it".
6. **It finishes the job.** Error and loading states for every form, the right-to-left version if you ship Arabic or Hebrew, then the whole Sauces pipeline builds it into your project, or into a fresh one.

Later screens keep the same look: `/sauces:design --screens "settings, checkout"`. Sauces designs your look and voice; your logo and brand name stay yours.

## Have a design? Cook it

```text
/sauces:cook https://figma.com/design/…  ./designs/  ./flow.pdf  ./brand.tokens.json
```

Mix anything in one call. Point at a folder and it picks up every design file inside.

| Source | What Sauces does with it |
|---|---|
| **Figma link** | Reads frames, variables and styles. Not connected yet? It offers to connect the Figma server and runs the command only when you say yes. |
| **PNG, JPG, WebP** | Reads layout, text, colors, spacing and components from each screenshot |
| **PDF** | Splits the pages and reads each one like a screenshot |
| **SVG** | Turns icons and illustrations into real project assets |
| **Design tokens** (`.tokens.json`) | Imports colors, spacing, radii, type and dark mode, aliases included |
| **CSS from Figma Dev Mode** | Saves the colors, fonts and radii you paste as exact design facts |

**It asks what pictures can't tell.** Screenshots don't know your exact brand colors, your corner radius or your font. So Sauces asks once, then reads all your screens and asks about every icon and image in one list, by name:

> I read all 33 screens and found 18 icons and 4 images. Do you have the real files?
> - `arrow-back`: login, settings +9 more
> - `eye` / `eye-off`: login, register
> - `logo`: splash, welcome, login

Hex, RGB, a theme file, a brand guide or a font zip all work. Anything you skip is measured from the images and flagged.

**Big flows are fine.** With more than three screens, it asks which to build now; the rest wait for `--screens settings,profile`. When the design changes later, it rebuilds only what changed.

## How it works

```mermaid
flowchart LR
    A[Your design] --> B(Ingest)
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
| **Ingest** | Turns your designs into screens, states, tokens and assets, with one reference image per state |
| **Scan** | Learns your platform, architecture, theme, components and languages, plus your own `AGENTS.md`, `CLAUDE.md` and project skills |
| **Plan** | Decides per element: reuse your component, extend it, make a new one, or make it a token. Suggests a design-system structure. Writes nothing until you approve. |
| **Build** | Tokens, assets, atoms, molecules, organisms, then screens. Localized, accessible, with previews and tests. |
| **Verify** | Renders every state, scores it 0 to 100 against the design, fixes and re-renders (three rounds max), then checks right-to-left |
| **Report · Guide · Demo · Tests** | Optional extras you pick after build (below) |

Stop anytime and run the same command to resume. If nothing changed, it does nothing. Add `--lite` for a cheaper first pass.

## It fits into your project

Sauces reads the room before it writes a line:

| Your folder has | Sauces will |
|---|---|
| An app it supports | **Follow** your patterns exactly. Spot a best-practice gap and it suggests a fix you can pick, with "keep as is" as the default. |
| Nothing yet | **Create** a project (`flutter create`, `create-expo-app`, Vite, or a tested starter for native Android, iOS and KMP), then build into it |
| Several apps | **Ask** which one. It never guesses. |

- **Your components first.** It reuses them, adds optional parameters (existing call sites don't change), or wraps them. It never overwrites one silently.
- **Your rules win.** Your `AGENTS.md`, `CLAUDE.md`, Copilot and Cursor rules and project skills decide how components are built and named.
- **Your design system, organized.** Atomic, layered or feature-first: Sauces suggests a structure from your design, you choose. Building a component library? `--design-system` turns a Figma library or component sheet into one.
- **A second pair of eyes.** It reviews the design itself for low contrast, tiny tap targets and near-duplicate colors, names the guideline behind each, and lets you decide.

## Every string translated, every layout mirrored

This is where hand-built screens cut corners, and where Sauces does the most work.

- Every piece of text lands in your **real string catalogs**: Android `res/`, Flutter ARB, Xcode string catalogs, next-intl, vue-i18n, Paraglide and the rest, in every language you ship. Existing keys are reused, never duplicated.
- **Right-to-left** layouts are built, rendered and checked, while emails, URLs, phone numbers and codes stay left to right.
- The **pseudo-locale** renders every screen with accented text about 30% longer, so clipped and hard-coded strings jump out.
- `/sauces:translate ar fr` fills missing translations and marks each one for human review.
- **Dark mode** and **every designed width** (phone, tablet, desktop) are paired and built from your frames.

## Proof you can see

Verify renders each state with your project's own test tooling and scores it against the design. Under the bar, it fixes and re-renders. If something only you can unblock is holding a screen back (a missing font, a stand-in icon), it asks instead of calling it done.

The **report** (`.sauces/report.html`, one file, works offline) opens with a compare view for every state: drag a divider, fade, blink, or look at the heatmap. Numbered markers explain every remaining difference. Then a component graph, reuse stats, fidelity per state and width, localization status, the design audit, TODOs and next steps. On the web it also checks accessible names, contrast, focus and keyboard reach on the live page.

## Extras after build

You pick, because each costs tokens. Or decide up front with `--with verify,report,tests`.

| Extra | What you get |
|---|---|
| **Verify** | Scores and fixes every state against the design, right-to-left included |
| **Report** | The HTML report above, ready to send to your team |
| **Guide** | `docs/ui-components.md`: a cheat sheet of every component with a real example, wired into `AGENTS.md`, `CLAUDE.md`, Copilot and Cursor rules so the next teammate or AI agent reuses instead of rebuilding |
| **Demo** | A dev-only gallery of every component in every state, in your real theme. It never ships. |
| **Tests** | UI tests with your own tools on all nine platforms: screenshot tests that lock in the verified look, flow tests that tap through the design, accessibility checks for labels, tap targets, 200% text, contrast and RTL |

## Commands

Shown as in Claude Code, Copilot, Antigravity and Gemini CLI. In Codex use `$sauces:cook`, or just ask.

| Command | Does |
|---|---|
| `/sauces:cook <sources…>` | Everything, start to finish, with resume |
| `/sauces:design [--quick\|--deep]` | Design session with you, then build |
| `/sauces:scaffold [platform]` | New project in an empty folder |
| `/sauces:ingest` · `scan-project` · `plan` · `build` | One step at a time |
| `/sauces:verify` · `report` | Score and fix · HTML report |
| `/sauces:guide [guide] [demo]` | Component guide · gallery |
| `/sauces:tests [screenshots] [flows] [a11y]` | UI tests |
| `/sauces:translate [locale…]` | Fill translation TODOs for review |

## Platforms

| Platform | UI | Architectures it follows | Verified with |
|---|---|---|---|
| Flutter | Widgets | BLoC/Cubit, Riverpod, Provider | Flutter rendering |
| Android | Jetpack Compose | MVVM/MVI, Hilt/Koin, Material 3 | Screenshot runner or device |
| iOS | SwiftUI | MVVM/TCA, SPM modules | Snapshots or Xcode UI tests |
| Compose Multiplatform | Compose in `commonMain` | Shared vs platform UI | Mobile host capture |
| React Native | Expo or bare | Expo Router, React Navigation, Zustand, Redux Toolkit | Maestro, Detox or device |
| React (`web-react`) | Next.js or Vite | Tailwind, CSS Modules, CSS-in-JS | Playwright, every designed width |
| Vue (`web-vue`) | Vue 3 / Nuxt 3 | `<script setup>`, Pinia | Playwright, every designed width |
| Svelte (`web-svelte`) | Svelte 5 / SvelteKit | Runes, scoped styles | Playwright, every designed width |
| HTML (`web-html`) | Static, Eleventy, Astro | Custom elements, CSS tokens | Playwright, every designed width |

You need your platform's usual toolchain; PDFs need `pdftoppm`. If Sauces can't render on your machine, verify hands you a checklist instead of a score.

## Settings & privacy

Everything lives in `.sauces/` inside your project and stays out of git automatically. Stricter verify: `.sauces/config.json` → `{ "fidelity_threshold": 95, "pseudo_locale": true }`.

Sauces bundles no MCP server and sends nothing anywhere by itself. Figma data only flows through a server you connected.

## Status

Alpha (v0.8), moving fast. See the [changelog](CHANGELOG.md). Web and Flutter have had the most use; native mobile end-to-end runs are newer, so expect rough edges. [Open an issue](https://github.com/siifii/sauces/issues) if something breaks.

## FAQ

- **Will it overwrite my components?** No. It reuses, extends or wraps them, and asks when none of that fits.
- **Do I need Figma?** No. Screenshots, PDFs, SVGs and token files work on their own.
- **My project isn't "best practice".** Fine. Sauces follows what you have; changes are suggestions with "keep as is" as the default.
- **I don't use Claude Code.** Sauces runs in GitHub Copilot, OpenAI Codex, Google Antigravity and Gemini CLI too. See [Install](#install).
- **I have no design and no project.** Run `/sauces:design`. You'll finish with an approved look built into a fresh, properly set-up app.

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
