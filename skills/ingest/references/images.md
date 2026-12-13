# Analyzing state images

Every state reference gets a `layout`: a tree describing what the image shows. `plan` maps its components to project components, `build` implements it, and `verify` checks the result against the same image.

## Converting images to opaque PNG

Opaque PNG files are copied unchanged to `.sauces/references/<screen>--<state>.png`. Convert JPG/WebP, and any PNG with transparency, to an opaque PNG while copying (alpha is composited onto white):

```bash
python3 -I -c "import sys; from PIL import Image; im = Image.open(sys.argv[1]); im = im.convert('RGBA') if 'A' in im.getbands() or 'transparency' in im.info else im.convert('RGB'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.getchannel('A')) if im.mode == 'RGBA' else bg.paste(im); bg.save(sys.argv[2])" "<src>" ".sauces/references/<screen>--<state>.png"
```

## Covers and boards

Used during grouping (SKILL.md step 3). An image that is not one screen is not a state:

- A section cover (wide, holding only a title or labels, no app UI) is skipped: record its source with `status: ok` and `reason: "section cover, not a screen"`.
- A board holding several phone frames side by side is skipped with `reason: "board with N frames: export each frame"`, and the summary names it. Never crop frames out of a board: the crops would carry the board's background and spacing into verify.

## Duplicate detection

Before adding a state from a candidate image, compare it with every existing state reference at the reference's size:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/visual_diff.py" "<candidate.png>" "<reference.png>" --out-dir ".sauces/references/_diff" --threshold 97
```

It prints a 0–100 score; exit 1 only means it is under 97. A score ≥ 97 makes the candidate only a **possible** duplicate: the score cannot tell states apart (default and loading can score 99.8). For each state scoring ≥ 97, open both images and compare the state-distinguishing elements: spinner or progress, error text or error-colored borders, empty-state placeholder, dark vs light theme, overlays (dialogs, sheets, toasts), selected/disabled controls. It duplicates only a state where none differ (several qualify: best score, then page order); if every match differs, it is a new state of that screen (rule 2 names it). Once confirmed, keep the higher-resolution image (larger width) as that state's reference, with `source` pointing at whichever source supplied it, and record the duplicate in the candidate's `reason` with `status: ok` (e.g. `"pages 1–3 duplicate login default/error/loading"`). Two files naming the same screen and state are duplicates too: keep the higher-resolution one. Delete `.sauces/references/_diff/` when grouping is done.

## Device pixel ratio

Measure in logical px. Pick the DPR from the image width:

| Image width | Assume DPR | Logical width |
|---|---|---|
| 1080 (common Android) | 2.625 (or 2.75 / 3 if the content says so) | ≈ 411 |
| 1170–1320 | 3 | 390–440 |
| 720–900 (e.g. 780) | 2 | 360–450 |
| 320–450 | 1 | same |

Anything else: choose the DPR, fractional if needed, that gives a logical width between 320 and 450 (tablets: up to 1024). A PDF raster's DPR follows from its width the same way. The DPR is a guess: record it on the layout root (`"assumed_dpr": 2`) and mention it in the summary. `agents/design-analyst.md` uses the same table.

## Choosing screens

Analysis is the costly part of ingest, so ask before paying for screens the person doesn't need yet. Ask in the same message as the design-facts question (`design-facts.md`) when both apply. After the references are written, when there are more than 3 screens, `.sauces/screens.json` doesn't exist and this isn't eval mode, ask once:

> I found N screens (M states): `login` (default, error), `home`, `profile`, … Analyzing and building all of them now costs the most tokens. Build all, or pick some for now? The rest stay ready for later with `/sauces:cook --screens <names>`. For a cheaper run overall, `/sauces:cook --lite` also trims verify.

Save the answer to `.sauces/screens.json` as `{"picked": [<screen ids>]}` (`["all"]` for all). Every screen not picked keeps its references but gets `"deferred": true` and no `layout`: don't analyze it. With `.sauces/screens.json` present, use it without asking. A screen id there that no longer exists is dropped; a new screen in the design is asked about.

## Layout cache

Never analyze the same image twice. Before dispatching, hash each reference:

```bash
python3 -I -c "import hashlib,sys;[print(hashlib.sha256(open(p,'rb').read()).hexdigest(), p) for p in sys.argv[1:]]" .sauces/references/<screen>--<state>.png ...
```

When `.sauces/layout-cache/<hash>.json` exists, use its `layout` and skip that state. After analysis, write each new layout to `.sauces/layout-cache/<hash>.json` as `{"layout": ...}`. Delete cache files whose hash no reference has anymore.

## Dispatching design-analyst

When the Agent (Task) tool is available, dispatch `sauces:design-analyst` once per screen with all its uncached states, all screens in one message so they run in parallel. The agent reads the first state in full and each other state only where it differs, which costs far less than one agent per state. List the `default` state first (else the first state); split a screen with more than 6 states into groups of up to 6, each starting with the same first state. Prompt each with:

```
Screen: <screen id>.
States (the first is analyzed in full, the others as differences from it):
- <state id> (<state name>): <absolute path to .sauces/references/<screen>--<state>.png>, <width>x<height> px, DPR <n> (logical <w>x<h>)
- ...
Known copy (supplementary, from <file>, only if present): <exact strings>
Return only the JSON object from your output contract.
```

When the first state is cached and others aren't, still list it first, because the agent needs it as the base; keep the cached layout for it.

Get the absolute path with `pwd`. Pass known copy only from a `description.md`/`README.md` beside the designs, and only as a hint for spelling: the agent reports what the image shows.

Each agent returns `{screen, states: [{state, layout}, ...]}`. Parse it. If it is not valid JSON or a listed state has no `layout`, re-dispatch once for the missing states with the parse error; if it fails again, analyze those images yourself. Store each `layout` (the root node, with `assumed_dpr`) on its state. Use the returned `state` only as a cross-check: if the agent disagrees with your grouping (for example it sees a spinner in a state named `default`), look again and fix the grouping or note the disagreement in the source's `reason`.

Without the Agent tool, read each image and produce the same JSON yourself, following the contract in `${CLAUDE_PLUGIN_ROOT}/agents/design-analyst.md`.

## The layout contract (summary)

Node: `{type, children?, text?, style?, component?, confidence}`. `children` is present only on container nodes (`column`, `row`, `stack`, and components that contain parts).

- `type`: `column`, `row`, `stack` (overlapping children), `text`, `image`, `component`.
- `text`: the exact visible string (for `text` nodes and labelled components).
- `style`: any of `color`, `background`, `size`, `weight`, `line_height`, `family`, `radius`, `padding` (number or `[top, right, bottom, left]`), `gap`, `border` (`{width, color}`), `width`, `height`, `align`. Raw logical px, not snapped. Colors as `#RRGGBB`.
- `component`: `{kind, variant}` with kind such as `button`, `text-field`, `link`, `icon`, `icon-button`, `checkbox`, `switch`, `card`, `list-item`, `app-bar`, `tab-bar`, `progress`, `divider`, `image`, `avatar`, `chip`; variant such as `filled`, `outlined`, `text`, `error`, `loading`, `disabled`.
- `confidence`: 0–1 for the node's type/component identification.
- Optional: `placeholder: true` on sample content (example emails, masked passwords), `description` for unlabelled icons. The full contract is in `${CLAUDE_PLUGIN_ROOT}/agents/design-analyst.md`.

## Snapping spacing and radii to the 4-pt grid

Layouts keep raw values. Tokens get snapped values:

1. Collect every `padding` side, `gap` and `radius` from all layouts (raw logical px). Ignore border widths and sizes.
2. Snap: values of 0 stay 0 (and are not recorded); values below 3 snap to 2 (hairline spacing); everything else rounds to the nearest multiple of 4 (14 → 16, 10 → 12, 6 → 8; a tie rounds up).
3. A fully rounded shape (pill or circle, radius ≥ half its height) records `radius` as half its height in the layout, and that value snapped in `radii`.
4. De-duplicate, sort ascending, and write `tokens.spacing` and `tokens.radii`.
5. When a raw value differs from its snapped value by more than 1 px, add it to the layout node's style as `"raw_note": "gap 14 → 16"`, so `plan` can decide whether the design meant it.

## Component candidates

Once every state has its `layout`, count the `component` nodes across all states and screens into `design_system.component_candidates` and add `repetition` signals, as `${CLAUDE_PLUGIN_ROOT}/skills/ingest/references/design-system-signals.md` §1–2 describes. Images never produce Figma signals.
