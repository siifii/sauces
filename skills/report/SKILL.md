---
name: report
description: This skill should be used when the user asks to "generate the report", "show the design audit", "summarize what was built", "component graph", "reuse stats", or runs "/sauces:report". Produces a self-contained .sauces/report.html with a design-versus-built compare view, a component graph, reuse stats, fidelity scores, localization status, the design audit, TODOs, best practices and next steps.
---

# Report

Render `.sauces/report.html` from the working state, then tell the user where it is and what matters most. The script does the work; do not hand-write HTML or recompute audit facts.

`${CLAUDE_PLUGIN_ROOT}` is the Sauces plugin root, two folders above this file. If your tool left it as literal text, substitute that absolute path everywhere.

## Hard rules

- The target root is the current working directory. Read only from `.sauces/`; write only `.sauces/report.html` (plus marking the stage in `state.json`).
- Never edit any `.sauces/` input to make the report look better. If a stage hasn't run, its section says "not run" — that is correct output.
- Report numbers exactly as the files give them. Never invent scores, counts or findings in the chat summary.
- Eval mode (`.sauces/eval-approve` exists): never ask; just render and summarize.

## 1. Check

If `.sauces/manifest.json` doesn't exist, say: "Nothing to report yet. Run `/sauces:ingest` (or `/sauces:cook`) first." and stop. Any other missing file is fine.

## 2. Render

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/report_render.py" --sauces-dir .sauces
```

- Exit 0: the report is at `.sauces/report.html`.
- Exit 3 (missing Pillow/numpy): show the install command from the error and stop.
- Any other failure: show the error output verbatim and stop. Do not write a report by hand.

The report opens with **Design vs built**: one compare view per rendered state (slide, fade, blink, difference, a slider over the fix rounds, numbered markers on the areas that differ). Point the user to it first.

Pass `--allow-cdn` only if the user asks for the mermaid-drawn graph; it loads one pinned, SRI-checked script from a CDN and stays off by default.

When `.sauces/design-diff.json` exists the report opens with a "What changed" section: changed, added, removed and unchanged states, copy and token changes, and the re-verified score of each unchanged state.

When `.sauces/identity/identity.json` exists (the design came from `/sauces:design`), the report adds an "Identity" section: the direction's name and reasons, color swatches with their roles, fonts and licenses, voice rules, and `brief.md` in the person's words.

In a design-system run (`manifest.json` has `"mode": "design-system"`) the report adds a "Component library" section with each component's decision, variants and scores.

Then record it:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/sauces_state.py" mark report
```

## 3. Summarize in chat

The report shows each best practice as followed, flagged or "not checked" from the run's evidence; never describe an unchecked one as followed. The palette lists each color's Figma name when it came from a Figma variable, and how many colors came from Figma versus pixels. Read `.sauces/design-audit.json`, `.sauces/verify/summary.json` and `.sauces/todos.json` (skip any that are missing) and reply in at most ~120 words:

1. The path: `.sauces/report.html` (say it is self-contained, opens in any browser and makes no network requests; the graph is inline SVG with its source as text).
2. One line of headline numbers: screens built, fidelity per state (or "verify not run"), TODO count.
   For `web-react`, `web-vue`, `web-svelte` and `web-html` add a **Breakpoints** line per screen base (the manifest `base`): the designed widths, which were built, which were verified with their default-state scores, and every `plan.json` `breakpoints[]` width without a design frame as "not designed, not verified". Never present an undesigned width as verified.
3. **The three most important audit findings**, one line each with the guideline it cites. Rank by severity (`high` > `medium` > `low`), then accessibility before consistency before everything else, then by order in the file. Mention a finding's linked design suggestion and its keep/apply decision if `plan.json` has one. If there are fewer than three findings, list what exists; if there is no audit, say so.
4. The first next step: an unresolved TODO, an unreadable source, or a state below threshold, whichever comes first.
