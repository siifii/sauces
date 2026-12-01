# Reading W3C Design Tokens (DTCG)

When the user supplies `.tokens.json` or `.tokens` files (from Tokens Studio, Style Dictionary, or Figma variable exports), parse them deterministically instead of reading them by hand:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/parse_dtcg.py" "<file1.tokens.json>" ...
```

- **Exit 0**: prints `{"version": 1, "tokens": {"colors": [...], "typography": [...], "spacing": [...], "radii": [...]}, "warnings": [...]}`. Record each file in `sources[]` with `kind: "dtcg"`, `status: "ok"` (and include any warnings in `reason`).
- **Exit 1**: invalid JSON or non-object root — record the file with `kind: "dtcg"`, `status: "unreadable"` and stderr as `reason`, then continue with other sources.

## Merging into `manifest.tokens`

Precedence: **Figma > DTCG > pixel-extracted**.

- **Colors**: every DTCG color keeps `origin: "dtcg"` and `source: {kind: "dtcg", name, alias_of?}` (plus `modes.dark` when present). Drop pixel-extracted colors within ΔE < 3 of a DTCG color; if a Figma color also matches within ΔE < 3, keep the Figma entry.
- **Typography**: merge DTCG typography tokens (`origin: "dtcg"`). Drop extracted styles with the same `(size, weight)` within 1 px.
- **Spacing & radii**: keep DTCG `{value, name, origin: "dtcg", source}` entries as exact values — **never snap** DTCG values to the 4-pt grid. Extracted values that do not match any DTCG value stay as plain snapped numbers.

DTCG files never produce screen states on their own; pair them with screenshots, PDFs, or Figma frames (or use `--design-system`).
