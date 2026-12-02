# Differences

Save what the fidelity-checker found, where, and what happened to it, in each result's `differences` in `.sauces/verify/summary.json`. The report draws a numbered marker for each region and prints these sentences beside it.

## Writing entries

- Write one entry per checker line, for each state the line names: `{"round", "regions", "text", "outcome"}`.
- `round`: the iteration whose `score.json` numbered the regions the checker looked at.
- `regions`: that state's numbers from the line, `[]` for `none`. Region numbers belong to one state and one round. Never reuse them for another state or a later round, and never write a number that is not in that round's `score.json`: drop the number, keep the entry.
- `text`: one plain sentence a person who doesn't code can read. No file paths, no code.
- `outcome`:
  - `fixed`: the fix was applied and kept.
  - `left`: the checker said "leave", or the fix was reverted in step 3 (end the text with "reverted: it broke <state>").
  - `rejected`: verify refused the fix (end the text with the reason).
- Write `remaining` exactly as before.

## Explain-only pass

Run it after the loop ends, never in a lite run.

1. For each state, read the `regions` of its final `score.json`. A region is covered when an entry with `round` equal to the final iteration names it.
2. For each screen with an uncovered region, dispatch the `fidelity-checker` agent once, saying "explain-only", with the same inputs as in the loop for every state of the screen, passed or not.
3. Record every returned line as an entry with `round` = the final iteration and `outcome: "left"`.

The pass never changes code, scores, `iterations` or `scores`. A region still uncovered after it stays uncovered: the report shows it as "not explained".
