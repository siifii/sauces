# Design-system mode (plan)

Applies when `.sauces/design-system` exists or `.sauces/manifest.json` has `"mode": "design-system"`.

- Items are tokens, assets and `atom`/`molecule`/`organism` components. There are no `screen` items and no screen-level recommendations. This is a convention only; `plan-schema.json` does not change.
- Set `design_ref` to `<component-id>#<state-id>` of the component's first variant (`button#primary-default`).
- Level comes from Figma naming (`Atoms/Button`). For sheets, a component made of other components is a `molecule` or `organism`; everything else is an `atom`.
- Decisions are the usual `token`, `reuse`, `extend`, `new`. Variants are the component's parameters: `extend` adds the missing variant or parameter, `new` creates all of them. Match existing components with `matching.md`.
- The structure recommendation (atomic, layered, feature-first, follow) works as for screens.
- Components whose states have `inferred: true` get `notes` starting `confirm:` and are listed in plan.md under `## Confirm these components` (name, variants read from the sheet) so the user can correct them before approving.
- Update mode applies unchanged: a removed component or variant becomes a recommendation, never a deletion.
