# Reading Figma sources

Figma data arrives only through a Figma MCP server the user chose to connect: the official server (`claude mcp add --transport http figma https://mcp.figma.com/mcp`) or a claude.ai Figma connector. The plugin does not bundle or enable one. Sauces never calls the Figma REST API itself and never asks for a token. When no server is connected it offers to run that one command, and runs it only after the person says yes (**Connect Figma** below).

## 1. Find the tools

Look through your available tools (including deferred ones you can load by name) for names ending in:

- `get_design_context`: structured design + code hints for a node (primary)
- `get_screenshot`: an image of a node
- `get_variable_defs`: the variables (colors, spacing, type) used by a node
- `get_metadata`: the node tree (ids, names, sizes) of a page or frame

Match the suffix under any server prefix, for example `mcp__figma__get_design_context` or `mcp__claude_ai_Figma__get_design_context`. If several servers offer them, prefer the one the user named, else the first that works. If a server's tool list also has `create_session` (current official Figma server), call it first with the fileKey and a one-line task description, and pass the returned id as `sessionId` where tools accept it. If its instructions name a skill to load before `get_design_context`, load it.

If none of the four tools exists, go to **Connect Figma** below, then record the source and move on with the other sources.

If the tools exist but every call fails, record `status: unreadable` with one of these reasons:

- An authentication error (unauthorized, 401, sign in, token expired): `` "Figma MCP isn't signed in. Run `/mcp`, choose figma and sign in, then run again." ``
- Anything else (no access, file not found): `"Figma MCP error: <message>"`.

### Connect Figma

A newly added server only loads after Claude Code restarts, and the Figma sign-in happens in the browser through `/mcp`, so this never finishes in the same run. Its job is to get the person one command closer, with their consent.

1. **Eval mode** (`.sauces/eval-approve` exists): never ask and never run `claude mcp`. Record the default reason below and move on.
2. **Already configured.** Run `claude mcp list` (it lists the configured servers with a status for each; read what you get, the exact wording differs between versions). If a server whose name or URL contains `figma` is listed, don't offer to add another: record `` "A Figma MCP server is configured but not loaded in this session. Restart Claude Code, run `/mcp`, sign in to Figma if it asks, then run again." `` and move on. If the command fails, skip this step.
3. **Ask** once per run, even with several Figma links:

   > This Figma link needs the Figma MCP server, which isn't connected. Connect it now?
   > 1. Yes, for all my projects (recommended)
   > 2. Yes, only for this project
   > 3. I'll connect the claude.ai Figma connector myself
   > 4. No, I'll export the frames as PNGs

4. **Act on the answer.** Run the command only after the person picked 1 or 2, from the project root:
   - 1: `claude mcp add -s user --transport http figma https://mcp.figma.com/mcp`
   - 2: `claude mcp add --transport http figma https://mcp.figma.com/mcp` (local scope: this project, this user)

   On exit 0, record `` "Figma MCP added. Restart Claude Code, run `/mcp`, choose figma and sign in, then run again." `` If it fails because a server named `figma` exists, use the step 2 reason. Any other failure: record the default reason with the error appended (`"… (claude mcp add failed: <message>)"`).
   - 3: record `"Connect the claude.ai Figma connector, restart Claude Code, then run again."`
   - 4: record `"Figma skipped. Export the frames as PNG (2× or higher) and ingest the folder."`
     Then ask the design-facts question (`design-facts.md`), so colors, radii and fonts are exact when the PNGs arrive.
   - An answer that is none of these, or no answer: the default reason.

Default reason, used exactly:

```json
{"ref": "<url>", "kind": "figma", "status": "unreadable", "reason": "No Figma MCP connected. Type `! claude mcp add --transport http figma https://mcp.figma.com/mcp` in Claude Code (or run it without the `!` in a terminal) or connect the claude.ai Figma connector, then restart Claude Code, sign in to Figma with `/mcp` and run again."}
```

Never add an MCP server any other way: no `.mcp.json`, no settings edits, no Figma token, and never without the person's answer in this run.

## 2. Parse the URL

| URL form | fileKey | nodeId |
|---|---|---|
| `figma.com/design/<fileKey>/<name>?node-id=<a>-<b>` | `<fileKey>` | `<a>:<b>` (replace `-` with `:`) |
| `figma.com/file/<fileKey>/<name>?node-id=...` (legacy) | `<fileKey>` | same conversion |
| `figma.com/design/<fileKey>/branch/<branchKey>/<name>` | `<branchKey>` | from `node-id` |
| `figma.com/proto/<fileKey>/<name>?node-id=...` (prototype link) | `<fileKey>` | from `node-id` (the frame shown) |
| `figma.com/spec/<fileKey>/<name>?node-id=...` (Dev Mode spec link) | `<fileKey>` | from `node-id` |
| `figma.com/make/<makeFileKey>/<name>` | `<makeFileKey>` | none |
| `figma.com/board/...` | FigJam. Mark `unreadable` with `reason: "FigJam boards are not UI designs."` |
| `figma.com/slides/...` | Slides. Mark `unreadable` with `reason: "Figma Slides files are not UI designs."` |

The `node-id` query value may be URL-encoded (`1%3A2`); decode it first. Without a node id, call `get_metadata` on the file/page and take its top-level frames.

## 3. Read frames

1. `get_metadata` on the node. If it is a page or section, its direct child frames are the screens; if it is a single frame, that frame is the screen.
2. For each frame: the frame name gives screen and state, using the same naming rules as files (`Login--Error`, `Login / Error`, `Login – error` → screen `login`, state `error`). Frames with the same base name are states of one screen. Variant properties such as `State=Error` also name the state.
3. `get_design_context` on each frame: use its structure, text and styles to build the state's `layout` with the contract in `images.md` (sizes in Figma are already logical px; set `assumed_dpr` to 1 relative to the frame).
4. `get_screenshot` on each frame for the reference PNG. If the result includes a downloadable image URL, fetch it into `.sauces/references/<screen>--<state>.png` with `curl -fsSL`. If it comes back only as an inline image you cannot write to disk, say so: keep the layout, do not create the state (a state needs a reference file), set `reason: "screenshot not saved to disk; export the frame as PNG and ingest it"` with `status: ok`, and tell the user in the summary that `verify` needs PNG exports of those frames. The exact screenshot return format differs between server versions; check what you get rather than assuming.

A PNG export of a frame also given in the arguments is a duplicate (SKILL.md §3): keep the higher-resolution file.

## 4. Variables into tokens

Call `get_variable_defs` on each frame (or the parent node once). Also read styles (text, color) when `get_design_context` or another returned result lists them; skip what no tool returned. Merge:

- **Colors:** `#RRGGBB` (or `#RRGGBBAA` with alpha `FF`) → `tokens.colors {hex, name: <variable name, kebab-case, last segment kept when the path adds no meaning: color/primary → primary>, origin: "figma", source: {kind: "variable", name: <Figma name as returned>, collection?, id?, node?}}`. `source.kind` is `variable` or `style`. Drop extracted colors within ΔE 3 of a Figma color.
- **Aliases:** resolve alias chains. The semantic variable keeps its name and records `source.alias_of` (the primitive's Figma name). Add the primitive as its own token only when a frame uses it directly.
- **Modes:** for a variable with several modes, the default (Light) value goes in `hex`; a mode named Dark, or clearly dark by luminance as in `${CLAUDE_PLUGIN_ROOT}/skills/plan/references/dark-mode.md`, goes in `modes.dark`. Never invent a dark value the file does not hold.
- **Numbers:** spacing/gap/padding variables → `tokens.spacing`, radius/corner → `tokens.radii`, each as `{value, name, origin: "figma", source}`. Plain numbers stay valid for sampled values. Figma values are intentional: never snap them.
- **Typography:** text styles (family, size, weight, line height) → `tokens.typography {name: <style name kebab-case, Title/Large → title-large>, …, origin: "figma", source: {kind: "style", name}}`.
- **Styles vs variables:** a variable and a style with the same value and role: keep the variable.

Record the source with `status: ok` and, when only part of it was usable, a `reason` saying which frames or kinds (variables, styles) were skipped and why.

## 5. Design-system signals

Collect these while reading the file and add them to `design_system.signals` (contract in `${CLAUDE_PLUGIN_ROOT}/skills/ingest/references/design-system-signals.md`). Record only what a tool returned in this run. Return formats differ between server versions: check what you actually get, and skip a signal rather than guess.

- **Naming (`figma-naming`).** From `get_metadata` on the page (or the file's top level when you have no node id), look at page, section, frame and component names. Atomic terms (`Atoms`, `Molecules`, `Organisms`, `Templates`, also as path prefixes like `Atoms/Button`) and layered terms (`Foundations`, `Tokens`, `Components`, `Patterns`) are signals. One signal per vocabulary found, with up to three example names as `evidence`.
- **Component sets (`component-set`).** A component set is a component whose variants are named `Property=Value` (for example `State=Error, Size=Large`); the metadata may show it as a component-set node with variant children, and instances often carry the variant string in their name. One signal per set: `"Button set with 6 variants (State × Size)"`. Use the set's name as a Figma component name for the matching candidate.
- **Variables (`variables`).** From `get_variable_defs`, count variables and, when the result shows them, collections. Call them tiered when there is a primitive layer (names or collections like `primitive/`, `core/`, `base/`, `palette/`, `ref/`) and a semantic layer that refers to it or is named by role (`semantic/`, `sys/`, `color/primary`, `surface`, `on-surface`). Detail example: `"2 collections: primitives (24), semantic (18); tiered"`. If the tool returns only flat name → value pairs, report the count and say the tiering is inferred from names.
- **Library (`library`).** If available on the connected server, use `get_libraries` (libraries enabled for the file) or `search_design_system` (components and variables from linked libraries); some versions of `get_design_context` also mark components that come from a library. Record a signal only when a result shows that the frames use library components or variables, naming the library.

If `get_metadata` is the only working tool, record naming and component sets only. If Figma is unreadable, record no Figma signals at all.
