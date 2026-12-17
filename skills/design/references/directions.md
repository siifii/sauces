# Design session: directions

Make 3 directions the person can react to. Directions are how they discover what they want, so make them really different, and make each one feel like it was made for them.

## 1. Three distinct concepts

- Give each direction a short name and one sentence that cite the brief: "Bakery paper: creamy beige surfaces and a serif heading like a hand-lettered menu, because you said 'homemade'." A reason that could apply to any brand is not a reason.
- They must differ in at least two of: layout (what leads the screen, how content is grouped), type (serif / grotesque / rounded / mono, size contrast), shape language (crisp / soft / mixed), density (airy / compact), color strategy (one accent / tonal / high contrast). Never the same layout in three colors.
- At least one direction stays close to what they literally asked for; at least one interprets it more boldly. Say which is which.
- Each direction has one memorable, specific detail that comes from their story (the paper-bag fold as a card edge, the menu-board divider lines, the shop-sign lettering as the heading style). No generic decoration.

## 2. Files

For round k (start at 1), direction n:

```
.sauces/identity/directions/round-<k>/<n>-<slug>/identity.json
.sauces/identity/directions/round-<k>/<n>-<slug>/<screen>.html
.sauces/identity/directions/round-<k>/<n>-<slug>/<screen>@<width>.png
.sauces/identity/directions/index.html
```

`index.html` always shows the latest round.

## 3. Screens

- One plain HTML file per screen with inline `<style>`: no framework, no external JS, no build. Tokens are CSS custom properties on `:root` named from the identity roles (`--color-brand`, `--color-on-brand`, `--color-surface`, `--color-surface-variant`, `--color-text`, `--color-text-variant`, `--color-outline`, `--color-error`, `--color-success`, `--radius-s|m|l`, `--space-*`), so `design_check.py` can read them and ingest can take them exactly.
- Frame size by target: a phone app is 390 × 844. A website is 390 (phone) and 1440 (desktop) wide, one HTML file per screen using a media query, rendered at both widths. Both platforms: the phone frame plus 1440 for the website screens. Set `inline-size` on `body` to the frame width for the phone frame.
- Use logical properties (`margin-inline-start`, `padding-inline`, `inset-inline-end`) so the RTL render works without rewrites.
- Content is realistic for their domain and written in the direction's voice: real-sounding item names, plain prices, short sentences. Never lorem ipsum, never "Item 1". Never present invented facts as theirs (awards, real prices): the person will replace them.
- Photos are placeholders: a block in a token color with a short caption of what photo goes there ("Photo: sourdough loaves cooling on a wooden board"). Never generate or fetch images.
- Icons are inline SVG from the named open-license set, drawn at the identity's stroke weight, `stroke="currentColor"`. Never emoji.
- Fonts: system fonts, or OFL fonts from Google Fonts via a `<link>`. Text must still read with the fallback font.
- Interactive elements are at least 44 px tall (48 px on Android-first apps); text pairs meet WCAG AA (4.5:1, 3:1 for 18 px+ or 14 px bold).

## 4. Render and gallery

Render each screen with the pinned Playwright, using the capture script from `${CLAUDE_PLUGIN_ROOT}/skills/verify/references/web-capture.md` (copy its `js` block to `.sauces/identity/capture.cjs` once):

```bash
npx -y -p playwright@1.61.1 -c 'NODE_PATH="$(dirname "$(dirname "$(command -v playwright)")")" node .sauces/identity/capture.cjs "file://<abs path>/<screen>.html" "<screen>@<width>.png" <width> <height> 1'
```

Height is 844 for the phone frame and 900 for 1440. If Playwright can't download (no network), say so and stop: the person can't judge directions they can't see.

Write `index.html`: the three directions side by side (stacked on narrow windows), each with its name, the one-sentence reason, a swatch row of its colors with role names, a type sample, and its screen PNGs at their real size or scaled down with a link to the full image. Keep the gallery itself neutral (white or light gray, system font) so it doesn't color the person's judgment.

## 5. Check before showing

Run `design_check.py` on every screen and `design_check.py --directions` on the round's direction folders, as SKILL.md section 5 says. A round is shown only when both are clean (or a remaining `low-contrast` finding is a color the person chose, kept with their say-so).

## 6. Revisions

Each feedback round is a new `round-<k>/`. Carry over only what the person kept; apply their words literally first ("warmer" moves hues toward red/yellow and surfaces toward cream; "calmer" reduces contrast, motion and density), then tell them what you changed and why.
