# Design facts: ask what images can't tell

A PNG, JPG or PDF shows pixels. It can't say the brand's exact colors, which font is used, whether the app's theme or the design wins, or what the real icons and logo are. Guessing those is where most visible differences come from, so ask once, early.

## When

After grouping (SKILL.md step 3), when none of the sources is a Figma link, a DTCG token file or a `/sauces:design` session, `.sauces/design-facts.json` doesn't exist, and this isn't eval mode. Ask in the same message as the screen question (`images.md`, Choosing screens) when both apply, so it's one round trip.

## Ask

> These designs are images, so a few things can only be guessed. Two ways to get them exact:
>
> **A Figma link** gives me the exact colors, fonts, sizes, icons and logo (it needs the Figma MCP server connected in Claude Code). Have one?
>
> If not, please tell me:
> 1. **Brand colors**: the hex codes (primary, text, background, error…), or a brand guide or SVG logo.
> 2. **Fonts**: the font names (Arabic and Latin if both), and the files if they aren't free fonts.
> 3. **Theme**: should the design's look become the app's theme, or should the new screens follow the theme the app already has?
> 4. **Icons and logo**: the SVG files, if you have them.
>
> Skip anything you don't know; I'll measure it from the images and flag it.

When a reference is narrower than 600 px (a 1× export), add: "These are 1× exports. 2× or 3× exports would make sizes much more accurate."

## Record

Write `.sauces/design-facts.json`:

```json
{"figma": null,
 "colors": [{"hex": "#1B8354", "name": "primary", "source": "typed by the person"}],
 "fonts": [{"family": "IBM Plex Sans Arabic", "script": "arabic", "files": []}],
 "theme": "follow-design | keep-app | unknown",
 "assets": ["/abs/path/logo.svg"]}
```

- **Figma link given**: add it to the sources (and to `.sauces/cook-sources.json` when cook started this), and restart ingest from step 1 with it. Figma values replace the measured ones.
- **Colors**: read SVGs with `extract_palette.py` (exact). Add each as a manifest color with `origin: "provided"` and its `name`. An extracted color within ΔE 8 of a provided one is replaced by it; say which moved and by how much.
- **Fonts**: set `family` on every typography token (by script when both are given). Plan and build use these names; a font with no files and no open-license source becomes a build TODO and a verify blocker, never a silent system font.
- **Theme**: `follow-design` presets the plan's brand-color question to `exact`; `keep-app` presets `theme`. Plan still shows what changes.
- **Assets**: copy each file to `.sauces/assets/` and add it to `manifest.assets` with `origin: "provided"`; it replaces a stand-in (icon set substitute, cropped logo).

Anything skipped stays as measured, and the summary says which facts are still guesses.
