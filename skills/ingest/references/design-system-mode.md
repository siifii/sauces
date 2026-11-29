# Design-system mode (ingest)

Applies when `.sauces/design-system` exists (the marker ingest reads to switch modes). The sources are a component library, not screens: write the same manifest, but components are `screens` and variants are `states`, and set the top-level `"mode": "design-system"` so the mode survives after the marker is removed.

## Figma

- Each **component set** is one manifest screen: `id` is the Figma name in kebab-case (`Input/Text` → `input-text`), `name` is the Figma name. A standalone component with no set is one screen with one `default` state.
- Each variant combination is one state. Put its properties in the state's `variant` object (`{"type": "primary", "size": "md", "state": "disabled"}`). The state `id` is the property values joined by `-` in property order, lowercased (`primary-md-disabled`). A component with a single variant uses `default`.
- State `name` is `default` for the first variant (or the one the file marks default), else `other`.
- The reference is the exported variant node image, saved under `.sauces/references/<component>--<state-id>.png`.
- Variables become tokens exactly as in `figma.md`.

## Component sheets (images, PDFs)

Read the sheet and list its components and their variants visually. Crop one reference per variant with Pillow into `.sauces/references/`. Record each variant state with `"inferred": true` and the `variant` properties as read from the sheet. Never invent a variant that is not drawn. If no component can be identified, stop with `✗ ingest (no components found in the sheet)`.

## Both

- Large variant matrix (more than 24 combinations): record the default variant of each property plus one variant per non-default value, not the full product, and say so in the summary.
- Still write the optional `design_system` object (component candidates, signals); occurrences count variants.
- Dark variants follow `${CLAUDE_PLUGIN_ROOT}/skills/plan/references/dark-mode.md` (`<state>-dark`).
