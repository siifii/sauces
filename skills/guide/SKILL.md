---
name: guide
description: This skill should be used when the user asks to "write a component guide", "make a cheat sheet", "document the components", "usage guidelines for the team", "help other agents reuse the components", "make a demo", "component gallery", or runs "/sauces:guide". Writes a component guide with a cheat sheet and usage rules into the target project, so people and AI agents reuse the existing components instead of rebuilding them, and optionally a dev-only demo gallery of every component.
argument-hint: "[guide] [demo]"
---

# Guide

Write what a teammate or another AI agent needs to reuse this project's UI without rebuilding it: a cheat sheet, the rules, and a real example per component. Optional: a demo gallery. Both are extras the person chose; keep them short, because every line costs whoever reads it.

`${CLAUDE_PLUGIN_ROOT}` is the Sauces plugin root, two folders above this file. If your tool left it as literal text, substitute that absolute path everywhere.

## Hard rules

- The target root is the current working directory. Write only the guide file, the agent pointer (section 3) and, with `demo`, the gallery files (section 4).
- Every fact comes from the code: names, paths, parameters, defaults, tokens and examples are read from source files, never invented. Unknown is "unknown".
- Never overwrite a file Sauces didn't write. A guide file without the `<!-- sauces:guide -->` marker on its first line is the person's: ask before replacing it, or write next to it.
- Only regenerate what's between Sauces' markers in a shared file; never touch the person's lines around them.

Arguments: none or `guide` → the guide; `demo` → the gallery; both → both.

## 1. Load

1. Read `.sauces/project-profile.json` (platform, `components[]`, `theme`, `localization`, `conventions`) and, when present, `.sauces/plan.json` (`structure`, `items`) and `.sauces/state.json` (`generated_files`, `changed_files`). Without a profile, say to run `/sauces:scan-project` (or `/sauces:cook`) first and stop.
2. The components to cover: every entry in `components[]` plus every `new` and `extend` item build wrote. Skip screens; a screen is not reused.
3. For each one, read only its signature (constructor, props, parameters with types and defaults, variants), not the whole file. Find one real call site with `grep` (a built screen first); that call is its example. With no call site, write the minimal call from the signature and say "(from the signature)".
4. Read the theme for the token names the components use: color roles, type styles, spacing and radius tokens.

## 2. Write the guide

Path: the project's docs folder (`docs/`, `doc/` or `documentation/`, whichever exists), else `docs/`. File: `ui-components.md`. First line `<!-- sauces:guide -->`. Sections, in order, nothing else:

1. `# UI components`: one line on what this is, the design-system structure (`structure.choice`, its folders) and the date.
2. `## Cheat sheet`: one table, one row per component: `Component | Use it for | Import / path | Key parameters`. Sorted atoms → molecules → organisms, then by name. "Use it for" is one plain phrase ("primary action on a screen", "email or password input").
3. `## Rules`: at most 8 bullets, each true for this project and naming its real API:
   - Reuse before you build: check the cheat sheet; extend a component with a parameter rather than copying it.
   - Where a new component goes (the structure's folders) and how it's named (`conventions`).
   - Colors, type, spacing and radii come from the theme (name the accessor, for example `Theme.of(context).colorScheme.primary`); never literal values.
   - User-facing text goes through the localization system (name the file and accessor); add every key to every locale.
   - Right-to-left: start/end, never left/right, when the project has an RTL locale.
   - Accessibility: labels on icon-only actions, touch targets at the platform minimum.
4. `## Components`: one `###` per component: its path, a parameters table (`Name | Type | Default | Notes`, only public ones), variants or states, and the example in a fenced block. No prose beyond one line on when not to use it, if there is a close sibling ("For a secondary action, use `GhostButton`").
5. `## Tokens`: a compact table per kind (color role → light/dark hex, type style → size/weight, spacing, radii) from the theme files.

Rerunning regenerates the file from the code (it's marked as Sauces').

## 3. Point AI agents at it

Agents read their instruction files, not `docs/`. For each of `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` and `.cursor/rules/` that **already exists** in the project, add or refresh this block (between the markers, nothing else changes):

```markdown
<!-- sauces:components -->
## UI components
Before building any UI, read `docs/ui-components.md`: reuse the components listed there, use theme tokens and localized strings, and add new components only where it says.
<!-- /sauces:components -->
```

For `.cursor/rules/`, write it as `.cursor/rules/ui-components.mdc` with `alwaysApply: true` frontmatter. Create none of these files when none exists; say in the summary that `AGENTS.md` with that block would let every agent find the guide, and offer it.

## 4. Demo

With `demo`, read `${CLAUDE_PLUGIN_ROOT}/skills/guide/references/demo.md` and follow it.

## 5. Check and summarize

- Every path in the guide exists; every example's component and parameter names appear in its source (`grep`). Fix any mismatch.
- With `demo`: run the platform's analyzer or type check on the gallery files and `lint_generated.py` per `demo.md`.
- Reply in at most ~80 words: the guide's path, the number of components covered, the agent files updated (or the offer), the demo's path and how to open it.
