# Brand colors: exact or theme

The brand-color question the approval gate asks every time the design's colors won't render exactly. Never decide it for the person: a brand color snapped to the nearest theme role, or a logo tinted with `onSurfaceVariant`, is the first thing a designer notices.

## 1. Fill `brand_colors`

Fill `plan.brand_colors` while mapping colors (`matching.md` section 4) and assets (section 3). It feeds the brand-color question at the approval gate, so it must show the person exactly what keeping the theme would cost them:

- `precision`: `approximate` when any manifest color has `origin: "extracted"` (read from PNG/JPG/PDF pixels: k-means averaging, compression and anti-aliasing shift a hex by a few ΔE), else `exact`.
- `differences`: one entry per design color that will **not** render as its design hex with `keep`: a name match with ΔE ≥ 3, a nearest-role mapping onto a derived (seed) palette, or a role whose current value differs from the design. `{design_hex, maps_to, current_hex (null when derived and unknown), delta_e (null when unknown), origin, used_by}`; `maps_to` is the role or token (`colorScheme.primary`, `AppColors.brand`), `used_by` the item ids. A design color that becomes an additive `token` item or matches with ΔE < 3 is not a difference.
- `assets`: every SVG or illustration asset item whose source has its own colors (more than one color, or a single color that is not `currentColor`/black). `colors` comes from `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/extract_palette.py" <file.svg>` (SVG colors are exact). With `theme`, single-color icons are tinted with a theme role; multi-color brand marks and illustrations always keep their fills.
- `provided`: the manifest colors with `origin: "provided"` (from `.sauces/design-facts.json`), else empty until the person gives exact values at the gate (hex codes, Figma styles, an SVG or a brand file).
- `choice`: `unanswered`, or preset from `.sauces/design-facts.json` `theme` (`follow-design` → `exact`, `keep-app` → `theme`); the gate then shows the table and says what was preset instead of asking. Eval mode writes `theme`.

When `differences` and `assets` are both empty and `precision` is `exact`, there is nothing to ask: set `choice: "theme"` and say "Brand colors: the design and the theme already match" in `plan.md`.

## 2. Ask

When `choice` is `unanswered`, the approval message (SKILL.md step 9) opens with this question, before the structure. One short block, in plain words:

1. One line on the trade-off: "Your design's brand colors differ from the app's current theme. I can match the design exactly, or keep your theme and use its nearest colors."
2. A table of `differences`: `Design | Would become | ΔE | Used by`. ΔE in plain words after the number (under 3 invisible, 3–6 noticeable side by side, over 6 a different shade). `unknown` for a derived role.
3. The `assets` with their own colors, one line each: "`logo.svg` (#0B6E4F, #FAC800): kept as drawn either way; single-color icons follow your choice."
4. When `precision` is `approximate`: "These colors were read from PNG pixels, so they may be a few shades off the real brand colors. If you have the exact values (hex codes, Figma color styles, a logo SVG or a brand guide), send them and I'll match those instead."
5. The question: "Brand colors: **exact** (change the theme to the design's colors, app-wide) or **theme** (keep your current colors)?"

When the session came from `/sauces:design` (manifest colors with `origin: "identity"`), say the person approved these colors in the design session and recommend `exact`.

## 3. Replies

- **`exact`**: set `choice: "exact"`. Set every `rec-design-theme-<n>` that covers a listed difference to its `pin-roles` option (never `fidelity-variant`: it only gets closer), and name in the confirmation every file and role that changes app-wide. A difference with no existing role to pin (a derived role the theme can't hold) becomes an additive `token` item with the design hex, and the items in `used_by` use that token. Single-color SVG icons are tinted with the design hex through a token, not a theme role.
- **`theme`**: set `choice: "theme"`. Keep every `rec-design-theme-*` at `keep`; the differences stay on the items as expected fidelity notes and verify reports them.
- **Exact values given** (hex codes typed, a Figma link, an SVG, a brand-guide image or PDF): record each as `provided` `{hex, name?, source}`. Read an SVG with `extract_palette.py` (exact). Read a Figma link's color styles or variables through the Figma MCP when the person has it connected (`${CLAUDE_PLUGIN_ROOT}/skills/ingest/references/figma.md`); without it, ask for the hex codes. A raster brand guide is approximate: ask for the codes printed on it. Then match each design color to the nearest provided color with ΔE < 8 and use the provided hex in its place everywhere in the plan (`differences`, token items, item notes). Say which colors moved and by how much. A design color with no provided match keeps its extracted hex and is named. Set `precision: "exact"` only when every design color was matched, then ask the exact-or-theme question again if it is still `unanswered`.
- **Per color** ("exact, but keep our red for errors"): apply `exact`, leave the named roles at `keep`, and list them in the confirmation.
- **Plain "approve" while `unanswered`**: do not approve. Ask only the brand-color question again, in one line, and wait.

Every reply rewrites the `## Brand colors` section of `plan.md` and revalidates `plan.json`.

## 4. Eval mode

Write `choice: "theme"` and never ask, so eval runs never change the existing theme.
