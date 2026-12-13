# Design facts: ask what images can't tell

A PNG, JPG or PDF shows pixels. It can't say the brand's exact colors, the real corner radii, which font is used, whether the app's theme or the design wins, or what the real icons and logo are. Guessing those is where most visible differences come from, so ask once, early.

## When

After grouping (SKILL.md step 3), when no source gives exact values, `.sauces/design-facts.json` doesn't exist, and this isn't eval mode. Exact sources are: a Figma link that was read (`status: ok`), a DTCG token file, or a `/sauces:design` session. A Figma link that ended `unreadable` doesn't count: ask, unless the person just chose to connect Figma (`figma.md`, Connect Figma, answers 1–3), because the next run reads Figma and these answers would be thrown away. When the Figma link was the only source and the person declined, still ask: the answers are saved for the run with PNG exports. Ask in the same message as the screen question (`images.md`, Choosing screens) when both apply, so it's one round trip.

## Ask

> These designs are images, so a few things can only be guessed. Two ways to get them exact:
>
> **A Figma link** gives me the exact colors, fonts, sizes, icons and logo (it needs the Figma MCP server connected in Claude Code). Have one?
>
> If not, please tell me:
> 1. **Brand colors**: hex codes are best (`#1B8354`), but anything exact works: RGB or HSL, the CSS, Tailwind or theme file that holds them, a brand guide, or an SVG logo. Name the role of each if you can: primary, secondary, background, surface, text, border, error, success.
> 2. **Corner radius**: the values in px (dp/pt) for buttons, text fields, cards, sheets or dialogs and chips, or "fully rounded". A scale like 4 / 8 / 12 / 16 is fine too.
> 3. **Fonts**: the font names (Arabic and Latin if both), the weights used (400, 500, 700…), and the files if they aren't free fonts. Heading and body sizes too, if you have a type scale.
> 4. **Theme**: should the design's look become the app's theme, or should the new screens follow the theme the app already has?
> 5. **Icons and logo**: a folder of SVGs, if you have one. After I've read the screens I'll list every icon and image by name, so you can match the rest in one go.
>
> Skip anything you don't know; I'll measure it from the images and flag it.

When a reference is narrower than 600 px (a 1× export), add: "These are 1× exports. 2× or 3× exports would make sizes much more accurate."

## Pasted CSS

People without the Figma MCP often copy CSS from Figma Dev Mode. Read it whenever it appears (cook arguments or a reply), even outside the question above, and merge it into `.sauces/design-facts.json`:

- `var(--Text-text-display, #1F2A37)`: the fallback is the value and the variable is the role. Name it in kebab-case from the variable's last part (`text-display`) and keep the full variable in `source` (`"css var --Text-text-display"`). A bare `#hex`, `rgb()` or `hsl()` without a variable gets a name only from its property (`background` on a button → ask, or leave it unnamed).
- `font-family`, `font-weight`, `font-size`, `line-height`, `letter-spacing`: a `type_scale` entry. A percentage line height multiplies the size (`118%` of 40 → 47.2); keep `letter_spacing` in px. Name it from the nearest variable or comment, else from its size (`display-40`).
- `border-radius`: a `radii` entry, named after the element when the person says which, else `radius-<value>`.
- Ignore layout-only properties (`text-align`, `display`, `width`, positions).

Say what you saved as a short table (value → role) and which values already exist in the project's theme.

## Record

Write `.sauces/design-facts.json`:

```json
{"figma": null,
 "colors": [{"hex": "#1B8354", "name": "primary", "source": "typed by the person"}],
 "radii": [{"value": 12, "name": "button", "source": "typed by the person"}],
 "fonts": [{"family": "IBM Plex Sans Arabic", "script": "arabic", "weights": [400, 700], "files": []}],
 "type_scale": [{"name": "title", "size": 24, "weight": 700}],
 "theme": "follow-design | keep-app | unknown",
 "assets": ["/abs/path/logo.svg"]}
```

- **Figma link given**: add it to the sources (and to `.sauces/cook-sources.json` when cook started this), and restart ingest from step 1 with it. Figma values replace the measured ones.
- **Colors**: store every color as `#RRGGBB` (`#RRGGBBAA` when it has alpha). Convert `rgb()`/`hsl()` and 0–1 floats exactly. Read a file the person points to (CSS custom properties, a Tailwind config, a JSON theme, Dart/Kotlin/Swift color constants, a brand-guide PDF's text) and take the values written there, with their names as roles. Read SVGs with `extract_palette.py` (exact). CMYK or Pantone has no exact screen value: convert, say it's approximate, and ask for the hex. A bare color word ("our green") is not a value: keep the measured color and say so. Add each as a manifest color with `origin: "provided"` and its `name`. An extracted color within ΔE 8 of a provided one is replaced by it; say which moved and by how much.
- **Radii**: add each to `tokens.radii` as `{value, name, origin: "provided"}`, in logical px (px, dp and pt are all logical; a value given for a 2× or 3× export is divided by it). "Fully rounded" becomes `{"value": 9999, "name": "pill"}`. A measured radius within 2 px of a provided one is replaced by it, and the design-analyst layouts' `radius` values are snapped to the provided one the same way (fully rounded shapes, `images.md` rule 3, stay as they are); say which moved.
- **Font files**: a folder or a `.zip` the person gives. Unzip into a temporary folder outside the project, list the weights, and record in `fonts[].files` only the weights the design uses (provided `weights`, else the measured ones), plus the license file (`OFL.txt` or similar). Build copies those, never the whole family. A font whose license you can't find gets a build TODO, as below.
- **Fonts**: set `family` on every typography token (by script when both are given). A measured weight that isn't among the given `weights` moves to the nearest one. Each `type_scale` entry with a size and weight becomes a typography token with `origin: "provided"`; a measured style within 1 px of its size and with the same weight takes its name and values. Plan and build use these names; a font with no files and no open-license source becomes a build TODO and a verify blocker, never a silent system font.
- **Theme**: `follow-design` presets the plan's brand-color question to `exact`; `keep-app` presets `theme`. Plan still shows what changes.
- **Assets**: copy each file to `.sauces/assets/` and add it to `manifest.assets` with `origin: "provided"`; it replaces a stand-in (icon set substitute, cropped logo).

Anything skipped stays as measured, and the summary says which facts are still guesses.
