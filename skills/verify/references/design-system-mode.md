# Design-system mode (verify)

Applies when `.sauces/design-system` exists or `.sauces/manifest.json` has `"mode": "design-system"`.

- The states to verify are every state of every component whose plan item is `new` or `extend`. A `reuse` component is the user's own: it is reported, not scored (not scored against the sheet).
- The render test instantiates the component with the state's `variant` properties on a canvas the size of the reference image, instead of seeding a screen. Web renders the Storybook iframe or the generated gallery anchored to the variant. The platform reference's render-test section still binds for capture, determinism and the right-to-left pass.
- Scoring, threshold, at most 3 fix rounds and the dark pass work as for screens; the result ids stay `<component>--<state-id>`.
- A variant that cannot be reached by parameters is a build bug: fix it by exposing the parameter, never by hard-coding the variant.
