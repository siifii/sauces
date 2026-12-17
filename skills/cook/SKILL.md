---
name: cook
description: This skill should be used when the user asks to "cook", "implement this design", "turn this Figma into code", "build these screens from the design", "design to code", or runs "/sauces:cook" with Figma links, PNG/JPG screenshots, PDFs or SVGs. Runs the full Sauces pipeline (ingest, scan, plan, build, verify, report) against the current mobile or web project, resumes where it stopped, and creates a project first when the folder is empty.
argument-hint: "[--lite] [--full] [--design-system] <figma-url | file | folder | glob>..."
---

# Cook

Run the pipeline on the design sources in `$ARGUMENTS`: ingest → scan-project → plan → build, then only the optional extras the person picks (verify, report, guide, demo, tests). Each stage is its own skill; cook runs them in order, resumes from the first stage that isn't done, picks the mode, and keeps the user posted.

`${CLAUDE_PLUGIN_ROOT}` is the Sauces plugin root, two folders above this file. If your tool left it as literal text, substitute that absolute path everywhere.

## Hard rules

- The target root is the current working directory. All state lives in `.sauces/` there.
- Run each stage by invoking its skill (`sauces:ingest`, `sauces:scan-project`, `sauces:scaffold`, `sauces:plan`, `sauces:build`, `sauces:verify`, `sauces:report`) and follow it fully. Never redo a stage's work by hand or skip its checks.
- Plan is the one human checkpoint. Never let build start until `.sauces/plan.json` has `"approved": true`.
- When a stage stops with a problem, stop cook too: print `✗ <stage> (<reason>)`, and say that `/sauces:cook` with the same sources resumes from that stage. Never continue past a failed stage.
- After build, run only the extras the person chose, per `${CLAUDE_PLUGIN_ROOT}/skills/cook/references/extras.md`. Never add output nobody asked for: no demo screens, usage docs, cheat sheets, READMEs or summary files outside that list.
- Never skip an unreadable source silently. Name each one at the end with its reason.
- Eval mode (`.sauces/eval-approve` exists): never ask. The stage skills know what to do in eval mode; let them. The file is single-use: delete it as the very last action of this cook run, whether cook finished, found nothing to do or stopped at a failed stage, and never earlier (scan, scaffold, plan, verify and report all read it). When plan ran in eval mode, say "Eval mode: the plan was approved automatically." in the final reply.

Before anything else, run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/version_check.py"` and print its line first (it names a newer release and how to update). Then check the Python libraries per `${CLAUDE_PLUGIN_ROOT}/skills/cook/references/python-setup.md`.

## 1. Sources and resume point

0. **Lite run.** If `$ARGUMENTS` contains `--lite`, remove it from the arguments and create `.sauces/lite` (empty). It makes this run cheaper: web screens keep only their narrowest frame, and verify skips the determinism pass, the pseudo-locale pass and all but one fix round. Like `eval-approve`, the file is for this run only: delete it with `rm -f .sauces/lite` as the very last action of this cook run, whatever the outcome, and say "Lite run" in the final reply with what was skipped.
0a. **Extras.** If `$ARGUMENTS` contains `--with <list>`, handle it per `extras.md` section 1.
0b. **Full run.** If `$ARGUMENTS` contains `--full`, remove it from the arguments; this run ignores update mode: `rm -rf .sauces/previous .sauces/design-diff.json` and go on.
0c. **Design-system mode.** If `$ARGUMENTS` contains `--design-system`, remove it from the arguments and create `.sauces/design-system` (empty). The sources are a component library (a Figma library, or a component sheet as image or PDF): components become manifest screens and variants become states, and every stage follows its `references/design-system-mode.md`. Design-system mode is defined everywhere as: `.sauces/design-system` exists OR `.sauces/manifest.json` has `"mode": "design-system"`. Ingest writes `"mode": "design-system"` into the manifest while the marker exists, so a resume past ingest (plan approval, a failed stage) keeps the mode through the manifest even though the marker is gone by then; a resume that has no manifest yet (ingest never completed) must be rerun with `--design-system`. A rerun on new sources without the flag after a design-system run is a normal screens run (ingest rewrites the manifest without `mode`). Like `lite`, the marker file is for this run only: delete it with `rm -f .sauces/design-system` as the very last action of this cook run, whatever the outcome, and say "Design-system run: N components, M variants" in the final reply, derived from the mode. Update mode (`--full` aside) works unchanged.
0d. **Screens.** If `$ARGUMENTS` contains `--screens <ids|all>`, remove it, add those ids to `picked` in `.sauces/screens.json` (or write `["all"]`), and run `sauces_state.py reset-from ingest`, so ingest analyzes them (cached layouts cost nothing) and plan treats them as an update.
1. Split `$ARGUMENTS` into Figma links (`https://…figma.com/…`) and local paths (files, folders, globs; expand globs; quote paths with spaces). With arguments, write them to `.sauces/cook-sources.json` as a JSON array of strings, exactly as given (only when the file is missing or holds a different list, so an unchanged rerun writes nothing). With no arguments, take the list from `.sauces/cook-sources.json`, so the hash below stays the same. If it is missing and `.sauces/identity/approved/` holds PNGs (a finished `/sauces:design` session), use `[".sauces/identity/approved"]` as the sources and write that list. Otherwise say: "Give me the design: `/sauces:cook <figma-url | file | folder>...`" and, outside eval mode, add "No design yet? Run `/sauces:design` and I'll design it with you first." Then stop. Never start a design session when the person gave sources.
   Words that are neither (`finish the whole design`) are a note for this run, never a path: don't hash them or fail on them. Pasted CSS declarations (Figma Dev Mode: `color: var(--Name, #hex)`, `font-family`, `border-radius`) are design facts: save them per `${CLAUDE_PLUGIN_ROOT}/skills/ingest/references/design-facts.md` (Pasted CSS), say what was saved, and with no other source ask for the design. An image pasted into the chat isn't a file: when it shows a source file name, look for that file in the project, `~/Downloads` and `~/Desktop`, and ask before using the folder it is in.
2. Hash the local sources. A missing path that looks like a path is a usage error: name it and stop.

   ```bash
   python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/sauces_state.py" hash <local paths...>
   ```

   With only Figma links, use the hash `figma-only`.
3. Ask for the resume point:

   ```bash
   python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/sauces_state.py" next --inputs-hash <H>
   ```

   - `done` and no Figma links: say "Nothing to do: the design hasn't changed and every stage is done. Report: `.sauces/report.html`" (only when it exists). Stop without running any stage or writing any file (only the eval-mode cleanup above, and `.sauces/design-system` removal if step 0c created it).
   - `done` with Figma links: Figma files can change remotely. Unless `--full` was given, take the update snapshot below first (it replaces the temporary-folder copy), rerun ingest (section 2, ingest row), then compare (`diff -rq`) `.sauces/previous/manifest.json` and `.sauces/previous/references/` with the new files. With `--full`, copy `.sauces/manifest.json`, `.sauces/references/` and `.sauces/assets/` to a temporary folder outside `.sauces/` instead, rerun ingest, then compare against that. Identical: say "Nothing to do: the Figma design is unchanged and every stage is done." and stop (same cleanup as above, including `.sauces/design-system` if present). Different: run `sauces_state.py reset-from scan` and continue from scan.
   - Any stage name: start there. Say which stage you resume from when it is not `ingest`.
   - **Update snapshot.** When `.sauces/manifest.json` exists, `--full` was not given and ingest will run again (hash changed, `--screens`, or the Figma comparison above differed): replace `.sauces/previous/` with copies of `manifest.json`, `references/` and `plan.json` (`rm -rf .sauces/previous && mkdir .sauces/previous && cp -R …`), then run ingest. After ingest succeeds, run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/design_diff.py" --old .sauces/previous --new .sauces -o .sauces/design-diff.json` and read `${CLAUDE_PLUGIN_ROOT}/skills/plan/references/update-mode.md` for what plan, build and verify do with it. Say "Update run: N changed, M added, K removed, J unchanged" in the final reply. If `design_diff.py` exits non-zero, delete `.sauces/design-diff.json` and run as a full run.

## 2. Run the stages

For each stage from the resume point on, print `▸ <stage>…`, invoke the skill, then print `✓ <stage> (<one-line result>)` and record it with `sauces_state.py mark <stage>` (the build, verify and report skills mark themselves; marking again is harmless).

| Stage | Invoke with | One-line result | Mark |
|---|---|---|---|
| ingest | the sources | screens, states, unreadable count | `mark ingest --inputs-hash <H>` |
| scan | (no args) | mode, platform, architecture | `mark scan` |
| plan | (no args) | items by decision, recommendations, approved by | `mark plan` once approved |
| build | (no args) | files created / changed, TODOs | (marks itself) |
| verify (if chosen) | (no args) | score per default state, passed count | (marks itself), or `skip verify` |
| report (if chosen) | (no args) | report path | (marks itself), or `skip report` |
| guide / demo (if chosen) | `guide` / `demo` | files written | none |
| tests (if chosen) | (no args) | tests added per kind, pass/fail | none |

Stage details:

- **After scan**, choose the mode with `${CLAUDE_PLUGIN_ROOT}/skills/cook/references/modes.md`. For create mode, print `▸ scaffold…`, invoke `sauces:scaffold` (it asks for platforms, creates the project and rescans), then `✓ scaffold (<project folder>, <structure>)`. Mark scan only once the mode is settled: right after scan in follow mode, after the user picked a project in ask mode, and only after a successful scaffold and rescan (a completed project is listed and selected if the profile is ambiguous) in create mode. If the user declines, a template handoff is pending, or scaffold refuses, leave scan unmarked and stop, so cook can resume after the user decision or completed template handoff.
- **Plan**:
  - If the resume point is `plan`, no earlier stage ran in this cook, `.sauces/plan.json` already has `"approved": true` (the user approved after the last cook stopped), and `plan.json` is newer than both `manifest.json` and `project-profile.json` (compare modification times; an older plan was made for other inputs), keep it: print `✓ plan (already approved)`, mark it and go on to build.
  - Otherwise run the plan skill. In eval mode it approves itself. Interactively it ends with the approval question: stop and wait for the user's reply, and handle it exactly as the plan skill's approval gate says. Once `approved: true`, mark plan and continue with build in the same conversation. If the user asks for changes, let the plan skill revise and ask again. If the conversation ends first, the next `/sauces:cook` resumes at plan and keeps the plan if it was approved in the meantime.
- **Build** refuses an unapproved plan; that is correct. Don't work around it.
- **After build**: choose and run the extras per `extras.md`. When the person picks `none`, skip verify and report and go to section 3.
- **Verify**: a state below the threshold is a result, not a failure. Continue to report and say which states fell short.

## 3. Finish

Reply in at most ~150 words:

1. What was built (files created and changed). When report ran: `.sauces/report.html` and its top three audit findings; when guide ran: the guide's path. Name the extras not run, one line, with their commands.
2. The mode (follow, create or the picked project) and the one-line result of every stage that ran.
3. Every unreadable source from `.sauces/manifest.json` with its reason (for a Figma link, repeat ingest's reason as written: it already says whether to restart, sign in with `/mcp` or add the server, and ends with running `/sauces:cook` again, which resumes from ingest).
4. Screens still deferred in the manifest, with `/sauces:cook --screens <ids>`.
5. The next step: TODOs to resolve (`.sauces/todos.json`), states below the threshold, or "review the diff and commit".

Then, in eval mode, delete `.sauces/eval-approve` (`rm -f .sauces/eval-approve`).
