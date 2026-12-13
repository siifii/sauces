# Asset inventory: ask for the real icons once, by name

Screenshots show icons and images as pixels. Without the real files, build falls back to the nearest icon in the project's icon set and verify flags every stand-in. Asking per screen is tiring and repeats the same icons, so read every screen first, then ask once with one named list.

## When

After every picked state has a `layout` (step 5, cached layouts included) and before tokens (step 6), when:

- the sources are images or PDFs (a Figma link that was read gives the real assets itself),
- not eval mode,
- and the inventory holds at least one name that has no answer yet (below).

Never ask while analysis is still running, and never once per screen.

## Collect

Walk every layout of every picked screen. Take each node whose `component.kind` is `icon`, `icon-button` (its icon), `image` or `avatar` with a drawn placeholder (a real photo is sample content: skip it). Also take a logo or illustration the layouts mark as an `image`.

Give each distinct thing one name, kebab-case, from what it depicts, not where it sits: `eye`, `eye-off`, `arrow-back`, `bell`, `face-id`, `logo`, `logo-wordmark`, `illustration-no-internet`. The same icon on several screens is one entry: compare the `description` and the size. Outlined and filled versions of one icon are two entries (`heart`, `heart-filled`). Mirror pairs used for RTL (`arrow-back` drawn both ways) are one entry: the platform mirrors it.

Write `.sauces/asset-inventory.json`:

```json
{"assets": [
  {"name": "arrow-back", "kind": "icon", "description": "left chevron, 1.5 px stroke", "size": 24,
   "screens": ["login", "nafath-verify", "settings"], "file": null, "answer": null}
]}
```

`kind` is `icon` or `illustration` (logos, images, illustrations), like `manifest.assets`. On a later run, keep the entries and answers already there, add new names, and drop names no layout uses anymore. Ask only about entries whose `answer` is `null`.

Before asking, settle what is already known: an SVG given as a source or in `design-facts.json` `assets` whose file stem matches a name (rules below) answers that entry with `answer: "provided"`.

## Ask

One message, grouped by kind, most used first. List each name with the screens it appears on (the first three, then "+N more"):

> I read all 33 screens and found 18 icons and 4 images. Do you have the real files? Point me to a folder and name the files like the list (or tell me which is which). Anything you don't have gets the closest icon from Material Symbols, and I'll flag it.
>
> **Icons (18)**
> - `arrow-back`: login, nafath-verify, settings +9 more
> - `eye` / `eye-off`: login, register
> - `face-id`: enable-face-id, welcome-back
> - …
>
> **Images (4)**
> - `logo`: splash, welcome, login
> - `illustration-no-internet`: no-internet
> - …
>
> Reply with a folder path, the files, "use stand-ins for the rest", or "none".

Name the project's real icon set (from `project-profile.json`: Material Symbols, SF Symbols, Lucide, the identity's `icons.set`…). When the list has more than 30 entries, show all icons but collapse names used on a single screen into one line per screen (`settings: toggle-on, globe, info`).

## Record

Match each file the person gives to a name:

1. File stem in lowercase kebab-case equals the name, after dropping a prefix `ic-`, `ic_`, `icon-` or `img-` and a suffix `-24`, `@2x` and the like.
2. Otherwise a stem that clearly names the same thing (`visibility` → `eye`, `back` → `arrow-back`). Say each match you made this way.
3. A file that matches nothing: list it once at the end and ask which name it is, or keep it as its own asset under its stem if the person says so.

For each match: copy the file to `.sauces/assets/<name>.<ext>` (SVG preferred; PNG/WebP for photos and complex illustrations), add `{path, kind, name, origin: "provided"}` to `manifest.assets`, set the entry's `file` and `answer: "provided"`, and add `"asset": "<name>"` on every layout node it came from. Classify an SVG `icon` or `illustration` with the SVG rules in SKILL.md step 2 when the kind in the inventory looks wrong.

Entries the person has no file for get `answer: "stand-in"` (or `"stand-in"` for all remaining after "use stand-ins for the rest" / "none"). Still set `"asset": "<name>"` on their layout nodes so plan and build use the same name. Plan maps them to the icon set and notes the substitution (`plan/references/matching.md`); verify lists them as blockers.

In the ingest summary, say: "Assets: N provided, M stand-ins (names)".
