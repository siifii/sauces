---
name: tests
description: This skill should be used when the user asks to "add UI tests", "write screenshot tests", "add golden tests", "lock the design with snapshots", "write flow tests", "add accessibility tests", "test the screens", or runs "/sauces:tests". Adds optional UI tests for the screens Sauces built (screenshot tests for states that passed verify, flow tests for what the design shows, accessibility checks) with the project's own test tooling, on every supported platform.
argument-hint: "[screenshots] [flows] [a11y]"
---

# Tests

Add UI tests that keep the built screens the way the design wants them. This is an optional extra the person chose. Build already wrote a test per screen that shows each state; this skill adds what those don't catch: a later change that quietly breaks the look (screenshot tests), what happens when someone taps through the screen (flow tests), and whether everyone can use it (accessibility checks).

`${CLAUDE_PLUGIN_ROOT}` is the Sauces plugin root, two folders above this file. If your tool left it as literal text, substitute that absolute path everywhere.

## Hard rules

- The target root is the current working directory. Write only test files, test baselines and, with the person's approval, test dependencies. Working files go in `.sauces/tests/`.
- Use the test tooling the project already has. A new test dependency is never added silently: name it, say why and what it costs (one dev dependency, a Gradle plugin, a CI step), and add it only after the person says yes. In eval mode, add none: skip the kinds that would need one and say so.
- Follow the project's own guides (`conventions.guides` in the profile) and its existing tests: folder, file naming, test helpers, fixtures, how state is seeded. A guide wins over the platform reference here.
- No hard-coded user-facing strings in tests. Find text through the project's string resources (`stringResource(Res.string.…)`, `AppLocalizations`, `t('…')`, `String(localized:)`), or by role, label resource or test tag. Sample data stays literal.
- Never fake behavior the design does not show (API calls, navigation targets, validation rules). Test only what the screen and its state holder already do; anything else is a `TODO(sauces)` comment in the test.
- Never edit, rename or delete an existing test or baseline Sauces didn't write. A file at a target path that is not in `.sauces/state.json` `generated_files` is the person's: pick a free name next to it.
- Production code changes are limited to accessibility fixes in code Sauces built (section 5) and to a test tag or accessibility identifier on a node a test can't find otherwise, in the style the project already uses. Never change the person's own components: report what fails.

Arguments: `screenshots`, `flows`, `a11y` in any combination; none → ask (section 2).

## 1. Load

1. Read `.sauces/project-profile.json` (platform, `screenshot_tooling`, `conventions`, `localization`), `.sauces/plan.json` (`screen` items and their paths), `.sauces/manifest.json` (states and layouts) and `.sauces/state.json` (`generated_files`). Without a plan or a build, say: "Build the screens first: `/sauces:cook`." and stop.
2. Read the platform reference: `${CLAUDE_PLUGIN_ROOT}/skills/tests/references/<platform>.md`. It is binding: tool choice, file places, commands, and its caveats.
3. Read `.sauces/verify/summary.json` when it exists, and the render test verify wrote (listed in `generated_files`). Its state seeding is what the screenshot tests reuse.
4. Read build's screen tests and the nearest existing UI tests in the project. Match their imports, helpers and style.

## 2. Choose

When the arguments name no kind, ask once, filling in what this project would use (from the reference and the profile):

> Which UI tests should I add for the N screens?
> 1. **Screenshots**: lock each screen's look so a later change can't quietly break it. Uses <tool>. <Only the K states that passed verify. | Needs verify first: run `/sauces:verify`.>
> 2. **Flows**: tap through what the design shows (typing, errors, tabs). Uses <tool>.
> 3. **Accessibility**: labels, touch-target size, 200% text, contrast and right-to-left. Uses <tool>.
>
> <Needs a new dev dependency: <name> (<why>). I'll add it only if you say yes.>
> Reply with numbers, `all` or `none`.

Save the answer to `.sauces/tests/choice.json` as `{"kinds": [...], "dependencies_approved": [...]}`. Eval mode: `["flows", "a11y"]` with no new dependency.

## 3. Screenshot tests

- Only for states whose verify result has `passed: true`. A state below the threshold would freeze a look that doesn't match the design: skip it and list it. Without `.sauces/verify/summary.json`, write none and say verify comes first.
- Reuse verify's state seeding (fixtures, launch arguments, seeded state holders). One test per screen that captures every passed state, plus the right-to-left render when the project ships an RTL locale, and dark states when they exist.
- Make renders deterministic: fixed device size and density, fixed font scale, the project's real fonts loaded, fixed clock and sample data, animations off. Each reference names the switches.
- Record the baselines with the tool's record command, then run the verify/compare command twice. Both must pass with no change. A baseline that differs between two runs is not kept: find the moving part (time, animation, async image) and fix it in the test.
- Baselines go where the tool keeps them (Roborazzi/Paparazzi folders, `__Snapshots__`, `goldens/`, Playwright's `*-snapshots/`). Never in `.sauces/`.
- Say once, in the summary, that baselines depend on the machine that records them (OS, fonts, GPU) and should be recorded where CI runs them.

## 4. Flow tests

Build flows from what the design actually shows, screen by screen:

- **Default state renders**: its main texts and actions are present (found through string resources).
- **Input**: every text field accepts text; a secure field hides it; a field with an error state in the design shows that error when the state holder is driven into it the way the screen already allows (an empty submit, when the state holder rejects it today). If nothing in the code produces the error, seed the error state and assert it renders, and leave a `TODO(sauces)` for the rule.
- **Selection**: tabs, chips, segmented controls, switches and checkboxes change their selected state and show the matching design state.
- **Actions**: a tap on each primary action calls what the screen already wires (a callback, an event to the state holder). Assert that call, never a navigation or result the code doesn't have.
- **States**: loading, empty and error states each render when seeded, with their texts and their retry action when the design shows one.

Keep each flow short and named after what it checks (`login_emptySubmit_showsFieldError`).

## 5. Accessibility checks

One test per screen, default state (plus RTL when the project ships an RTL locale):

- **Labels**: every icon button and meaningful image has an accessible label; decorative images are hidden from assistive tech.
- **Touch targets**: interactive elements are at least 48×48 dp (Android, Compose, Flutter), 44×44 pt (iOS) or 24×24 CSS px (web, WCAG 2.2 AA).
- **Large text**: the screen at 200% text scale keeps every text visible, without clipping or overlap, where the platform can check it; otherwise capture it for review and say so.
- **Contrast**: text against its background meets 4.5:1 (3:1 for large text), with the platform's checker when there is one (the reference names it).
- **Right-to-left**: layout mirrors; numbers, emails and codes stay left-to-right.

A failure in code Sauces built is fixed there (a missing label from the string catalog in every locale, a padded touch target), then the test is rerun. A failure in the person's own components is reported with the component and the fix, not changed.

## 6. Run

Run every new test with the reference's command and fix test code until it passes. Never weaken an assertion, raise a tolerance past the reference's default, or delete a test to get green. If a tool is missing or no device or simulator is available, say exactly which tests could not run; never claim they pass.

Record the files: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/sauces_state.py" add-files generated <test files and baselines>` and, for accessibility fixes, `add-files changed <files>`.

## 7. Summarise

Reply in at most ~120 words: tests added per kind with file paths, how many states got screenshots and which were skipped (and why), accessibility findings fixed and those left in the person's components, dependencies added, the commands to run the tests and to re-record baselines, and anything that couldn't run.
