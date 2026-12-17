#!/usr/bin/env python3
"""Parse W3C Design Tokens (DTCG .tokens.json / .tokens) into Sauces manifest tokens.

Stdlib-only helper for `sauces:ingest`. Resolves token groups, inherited `$type`,
alias references (`{group.token}`) with cycle detection, sRGB color objects,
`px`/`rem` dimensions (spacing and radii), typography composites, and optional
dark-mode `$extensions`.

Exit codes: 0 on success, 1 on malformed token JSON, 2 on usage / missing file error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ALIAS_RE = re.compile(r"^\{([^{}]+)\}$")
DIM_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(px|rem)?\s*$", re.I)

FONT_WEIGHTS = {
    "thin": 100,
    "hairline": 100,
    "extra-light": 200,
    "extralight": 200,
    "ultralight": 200,
    "light": 300,
    "normal": 400,
    "regular": 400,
    "medium": 500,
    "semi-bold": 600,
    "semibold": 600,
    "demibold": 600,
    "bold": 700,
    "extra-bold": 800,
    "extrabold": 800,
    "ultrabold": 800,
    "black": 900,
    "heavy": 900,
}

RADII_HINTS = ("radius", "radii", "corner", "round")
SPACING_HINTS = ("space", "spacing", "gap", "padding", "inset", "margin")
STRIP_PREFIXES = {
    "color": {"color", "colors", "colour", "colours"},
    "spacing": {"space", "spacing", "gap", "padding"},
    "radii": {"radius", "radii", "corner", "corners"},
    "typography": {"typography", "type", "text", "font"},
}


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        prog="parse_dtcg.py",
        description="Parse W3C DTCG .tokens.json/.tokens files into Sauces manifest tokens.",
    )
    p.add_argument("files", nargs="+", help="one or more DTCG token files (.tokens.json, .tokens)")
    p.add_argument("--rem-base", type=float, default=16.0, help="px per rem (default: 16)")
    p.add_argument("-o", "--out", help="write JSON output to this file instead of stdout")
    return p.parse_args(argv)


def to_kebab(parts, category=None):
    segs = list(parts)
    if category and len(segs) > 1 and segs[0].lower() in STRIP_PREFIXES.get(category, set()):
        segs = segs[1:]
    joined = "-".join(segs)
    joined = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", joined)
    joined = re.sub(r"[^a-zA-Z0-9]+", "-", joined).strip("-").lower()
    return joined or "token"


def collect_tokens(tree, prefix=(), inherited_type=None, out=None):
    if out is None:
        out = {}
    if not isinstance(tree, dict):
        return out
    group_type = tree.get("$type", inherited_type)
    if "$value" in tree:
        path = ".".join(prefix)
        out[path] = {
            "path": path,
            "parts": list(prefix),
            "type": group_type,
            "value": tree["$value"],
            "extensions": tree.get("$extensions") if isinstance(tree.get("$extensions"), dict) else {},
        }
        return out
    for key, val in tree.items():
        if key.startswith("$"):
            continue
        if isinstance(val, dict):
            collect_tokens(val, (*prefix, key), group_type, out)
    return out


def resolve_value(val, flat, seen=None):
    """Resolve alias chains. Returns (resolved_value, first_alias_target, warning_or_None)."""
    if not isinstance(val, str):
        return val, None, None
    m = ALIAS_RE.match(val.strip())
    if not m:
        return val, None, None
    target = m.group(1).strip()
    seen = set() if seen is None else set(seen)
    if target in seen:
        return None, target, f"Alias cycle involving '{target}'"
    if target not in flat:
        return None, target, f"Unresolved alias '{{{target}}}'"
    seen.add(target)
    resolved, _, warn = resolve_value(flat[target]["value"], flat, seen)
    return resolved, target, warn


def normalize_hex(val):
    if isinstance(val, dict):
        if isinstance(val.get("hex"), str):
            return normalize_hex(val["hex"])
        if val.get("colorSpace") in (None, "srgb") and isinstance(val.get("components"), list):
            comps = val["components"]
            if len(comps) >= 3 and all(isinstance(c, (int, float)) for c in comps[:3]):
                rgb = [max(0, min(255, round(float(c) * 255))) for c in comps[:3]]
                return "#%02X%02X%02X" % tuple(rgb)
        return None
    if not isinstance(val, str):
        return None
    s = val.strip()
    if not s.startswith("#"):
        return None
    body = s[1:]
    if len(body) == 3 and all(c in "0123456789abcdefABCDEF" for c in body):
        return "#" + "".join(c * 2 for c in body).upper()
    if len(body) == 6 and all(c in "0123456789abcdefABCDEF" for c in body):
        return "#" + body.upper()
    if len(body) == 8 and all(c in "0123456789abcdefABCDEF" for c in body):
        if body[6:].upper() == "FF":
            return "#" + body[:6].upper()
    return None


def parse_dimension(val, rem_base=16.0):
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        num = float(val)
        return int(num) if num.is_integer() else round(num, 2)
    if isinstance(val, dict) and isinstance(val.get("value"), (int, float)):
        unit = str(val.get("unit", "px")).lower()
        num = float(val["value"]) * (rem_base if unit == "rem" else 1.0)
        return int(num) if num.is_integer() else round(num, 2)
    if isinstance(val, str):
        m = DIM_RE.match(val)
        if m:
            num = float(m.group(1))
            unit = (m.group(2) or "px").lower()
            px = num * (rem_base if unit == "rem" else 1.0)
            return int(px) if px.is_integer() else round(px, 2)
    return None


def parse_weight(val):
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return int(round(val))
    if isinstance(val, str):
        s = val.strip().lower()
        if s.isdigit():
            return int(s)
        return FONT_WEIGHTS.get(s)
    return None


def extract_dark_mode(extensions, flat, warnings, path):
    for key in ("mode", "modes", "com.figma.modes"):
        block = extensions.get(key)
        if isinstance(block, dict):
            for mode_key, raw in block.items():
                if mode_key.lower() == "dark":
                    resolved, _, warn = resolve_value(raw, flat, seen={path})
                    if warn:
                        warnings.append(f"{path} (dark mode): {warn}")
                        return None
                    return normalize_hex(resolved)
    return None


def parse_dtcg_files(paths, rem_base=16.0):
    flat = {}
    for raw_path in paths:
        p = Path(raw_path)
        if not p.is_file():
            print(f"File not found: {raw_path}", file=sys.stderr)
            raise SystemExit(2)
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Invalid JSON in {raw_path}: {exc}", file=sys.stderr)
            raise SystemExit(1)
        if not isinstance(data, dict):
            print(f"Expected JSON object at root of {raw_path}", file=sys.stderr)
            raise SystemExit(1)
        collect_tokens(data, out=flat)

    colors, typography, spacing, radii, warnings = [], [], [], [], []

    for path, entry in flat.items():
        ttype = (entry["type"] or "").lower()
        val, alias_of, warn = resolve_value(entry["value"], flat, seen={path})
        if warn:
            warnings.append(f"{path}: {warn}")
            continue

        source = {"kind": "dtcg", "name": path}
        if alias_of:
            source["alias_of"] = alias_of

        if ttype == "color":
            hx = normalize_hex(val)
            if not hx:
                warnings.append(f"{path}: unsupported color value")
                continue
            item = {"hex": hx, "name": to_kebab(entry["parts"], "color"), "origin": "dtcg", "source": source}
            dark = extract_dark_mode(entry["extensions"], flat, warnings, path)
            if dark:
                item["modes"] = {"dark": dark}
            colors.append(item)

        elif ttype == "dimension":
            px = parse_dimension(val, rem_base)
            if px is None:
                warnings.append(f"{path}: unsupported dimension value")
                continue
            lower_path = path.lower()
            if any(h in lower_path for h in RADII_HINTS):
                radii.append({
                    "value": px,
                    "name": to_kebab(entry["parts"], "radii"),
                    "origin": "dtcg",
                    "source": source,
                })
            elif any(h in lower_path for h in SPACING_HINTS):
                spacing.append({
                    "value": px,
                    "name": to_kebab(entry["parts"], "spacing"),
                    "origin": "dtcg",
                    "source": source,
                })

        elif ttype == "typography" and isinstance(val, dict):
            raw_size, _, w1 = resolve_value(val.get("fontSize"), flat, seen={path})
            raw_weight, _, w2 = resolve_value(val.get("fontWeight"), flat, seen={path})
            raw_family, _, w3 = resolve_value(val.get("fontFamily"), flat, seen={path})
            raw_lh, _, w4 = resolve_value(val.get("lineHeight"), flat, seen={path})
            for w in (w1, w2, w3, w4):
                if w:
                    warnings.append(f"{path}: {w}")
            size = parse_dimension(raw_size, rem_base)
            weight = parse_weight(raw_weight) if raw_weight is not None else 400
            if size is None or weight is None:
                warnings.append(f"{path}: incomplete typography token")
                continue
            item = {
                "name": to_kebab(entry["parts"], "typography"),
                "size": size,
                "weight": weight,
                "origin": "dtcg",
                "source": source,
            }
            if isinstance(raw_family, list) and raw_family:
                item["family"] = str(raw_family[0])
            elif isinstance(raw_family, str) and raw_family.strip():
                item["family"] = raw_family.strip()
            if isinstance(raw_lh, (int, float)) and not isinstance(raw_lh, bool):
                lh_px = raw_lh * size if raw_lh <= 4 else raw_lh
                item["line_height"] = int(round(lh_px))
            elif raw_lh is not None:
                lh_px = parse_dimension(raw_lh, rem_base)
                if lh_px is not None:
                    item["line_height"] = int(round(lh_px))
            typography.append(item)

    return {
        "version": 1,
        "tokens": {
            "colors": colors,
            "typography": typography,
            "spacing": spacing,
            "radii": radii,
        },
        "warnings": warnings,
    }


def main(argv=None):
    args = parse_args(argv)
    result = parse_dtcg_files(args.files, rem_base=args.rem_base)
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
