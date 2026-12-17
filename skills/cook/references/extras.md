# Optional extras after build

Build is where the person's code is written. What comes after costs tokens and is optional: the person picks it. Never run an extra they didn't choose, and never invent one (a README, a demo, usage notes, a summary file) that isn't on this list.

| Extra | What it does | Cost | How cook runs it |
|---|---|---|---|
| `verify` | Renders every built state and scores it 0–100 against the design, fixes what falls short, checks right-to-left | High | `sauces:verify` |
| `verify-quick` | One render and score per state, one fix round, no determinism or pseudo-locale pass | Medium | create `.sauces/lite`, then `sauces:verify` |
| `report` | `.sauces/report.html`: component graph, reuse stats, fidelity, design audit, next steps | Low–medium | `sauces:report` |
| `guide` | A component guide and cheat sheet in the project, so the team and other AI agents reuse the components instead of rebuilding them | Low | `sauces:guide` |
| `demo` | A dev-only gallery showing every component and its variants | Medium | `sauces:guide demo` |
| `tests` | UI tests with the project's own tooling: screenshot tests for states that passed verify, flow tests for what the design shows, accessibility checks | Medium | `sauces:tests` (it asks which kinds) |

## 1. Choose

- `--with <list>` in the cook arguments (comma-separated ids from the table, `all` or `none`) decides without asking. Remove it from the arguments and save it to `.sauces/extras.json` as `{"with": [...]}`, so a resumed run keeps the choice.
- Otherwise, when `.sauces/extras.json` exists, use it. Delete it whenever a cook run starts at ingest, so new designs ask again.
- Otherwise, after `✓ build`, stop and ask once:

  > Build is done. These extras are optional, and each one costs extra tokens:
  > 1. **verify**: score every screen against the design and fix what's off (full, or `quick`)
  > 2. **report**: an HTML report with the component graph, reuse stats and design audit
  > 3. **guide**: a component guide and cheat sheet for your team and AI agents
  > 4. **demo**: a dev-only gallery screen with every component
  > 5. **tests**: UI tests: screenshots (after verify), tap-through flows, accessibility checks
  >
  > Reply with numbers (for example `1 quick, 3`), `all` or `none`.

  Save the answer to `.sauces/extras.json`. A reply that names none of them is a question back, not `none`.
- Eval mode: `["verify", "report"]`, without asking.

## 2. Run

Run the chosen extras in table order. verify before report, so the report shows the scores, and before tests, so screenshot tests only lock in states that passed. For a stage the person didn't choose, record the skip so a later `/sauces:cook` doesn't resume into it:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/sauces_state.py" skip verify   # and/or: skip report
```

When `verify` and `verify-quick` are both chosen, run `verify`. When `.sauces/lite` already exists (a `--lite` run), `verify` runs quick anyway.

When verify stops to ask about blockers (`skills/verify/references/blockers.md`), wait for the answer, let verify apply it, then run the remaining extras.

Any of them can still run later: `/sauces:verify`, `/sauces:report`, `/sauces:guide`, `/sauces:guide demo`, `/sauces:tests`.
