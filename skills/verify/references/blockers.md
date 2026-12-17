# Blockers: what only the person can unblock

Verify fixes what it may fix on its own. Some differences need the person: a font file nobody has, a theme value they chose to keep, a size on one of their own components, real icons instead of stand-ins. Never end verify quietly with states under the threshold because of these. Ask.

## 1. Collect

After the last iteration of every screen, go through every state's `remaining` and rejected fixes. A **blocker** is a difference whose fix needs the person's OK or something only they have:

| Cause | The fix to offer |
|---|---|
| The design's font isn't in the project (`family` unknown, a `TODO` for the brand font) | "Tell me the font's name, or send the files, and I'll bundle it" (licensing per the build reference) |
| A theme role or style the plan kept (`choice: "keep"`) differs from the design | Change that role or style app-wide, naming what else uses it |
| One of the person's own components renders differently (height, radius, padding) | `extend` it with a parameter whose default keeps today's look, and pass the design value on the new screens only |
| A stand-in asset (icon set substitute, cropped or placeholder logo, missing illustration) | "Send the SVGs, or the Figma link, and I'll swap them in" |
| The plan's value and the design disagree (a measured size that was off) and no approved recommendation covers it | Correct the value, saying where it applies |

Not blockers: device chrome (status bar, home indicator), fixture content (names, IDs, numbers), focus or caret differences, shadows the renderer doesn't draw. Mention them once in one line as expected.

Group blockers by cause across all states, so one font problem is one line, with the states it affects.

## 2. Ask

Outside eval mode, when any blocker exists, end with one message, before the summary table:

> N of M states are under <threshold>. These need your OK to fix:
> 1. **Font**: the design uses a font that isn't in the project, so every text is off. Its name (or the files)? Affects all M states.
> 2. **Title style**: `headlineLarge` 32 → 36 Bold, app-wide (used by …).
> 3. **EhkamButton height**: add `height` (default 44, so existing buttons don't change), 40 on the new screens.
> 4. **Icons**: 6 Lucide stand-ins. Send the SVGs or the Figma link.
>
> Reply with numbers, `all`, or `none` to keep things as they are.

Then end your turn.

## 3. Apply

Apply each chosen blocker the way build would (`${CLAUDE_PLUGIN_ROOT}/skills/build/references/<platform>.md`): theme changes first, then component extensions, then assets. Run the build skill's checks on the changed files. Re-render and score the affected screens once more (`iter-<k+1>`), update `summary.json`, and report the new scores. A blocker that needs input the person didn't give (a font name, files) stays in `remaining` with "waiting for …".

`none`, or blockers left unchosen: keep them in `remaining` and say plainly in the final message how many states are under the threshold and why. Never call a run with states under the threshold done.

Eval mode: don't ask; record the blockers in `remaining`.
