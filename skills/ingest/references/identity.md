# Ingest: screens from a design session

When the sources are `.sauces/identity/approved` and `.sauces/identity/identity.json` exists, the screens came from `/sauces:design`: Sauces drew them as HTML, and the person approved them. Ingest them like any image folder (screens and states from the `<screen>@<width>--<state>.png` names, one reference PNG per state), with these differences:

- **Tokens come from the identity, exactly**, not estimated from pixels. Write every `colors` role as a manifest color token with its light hex, `"origin": "identity"` and the role as its name; put the dark value in the token's `modes.dark`. Typography from `type` (heading and body families, the size scale), spacing from `shape.spacing`, radii from `shape.radius`. Do not run palette extraction on these PNGs.
- **Text comes from the HTML** beside each PNG (`<screen>@<width>--<state>.html`): read its text nodes, `alt`, `aria-label` and `placeholder` values in document order for the state's copy. Photo placeholder captions ("Photo: …") are image descriptions for an asset placeholder, not copy.
- **Layout** may use the HTML structure (headings, lists, buttons, inputs, their CSS sizes) to fill the state's `layout` tree; measurements come from the CSS values, in px at the frame width.
- **Icons** are inline SVG from the identity's `icons.set`: record each as an asset with that set's name for the icon when the SVG has one (the session names it in a comment or `aria-label`), so build reuses the project's icon library or the named set instead of tracing.
- **RTL renders** (`dir="rtl"` in the HTML) are references for the RTL pass, not extra screens.
- Every source still gets a `sources[]` entry. Note `"reason": "design session"` on them so the plan and report can say where the design came from.
