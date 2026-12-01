#!/usr/bin/env python3
"""Check design-session mockups (plain HTML/CSS) for generic-AI tells, contrast and targets.

Stdlib only. Reads each HTML file's <style> blocks, style="" attributes and text nodes.
Prints {"findings": [{"file", "line", "rule", "text"}]}; exits 0 clean, 1 with findings,
2 on a usage error (no files, missing file).

Rules:
  gradient-text         background-clip: text (or -webkit-) on any rule
  default-ai-gradient   a gradient with 2+ stops in the indigo/violet family
                        (hue 230-290 deg, saturation >= 50%)
  colored-glow          box-shadow/text-shadow with blur >= 24px in a non-gray color
  glass-overuse         backdrop-filter in 2 or more rules
  emoji-text            a text node with an emoji or pictograph (U+1F300-1FAFF,
                        U+2600-27BF, includes the sparkle)
  tracked-uppercase     more than --max-tracked-upper (default 3) rules with both
                        text-transform: uppercase and letter-spacing > 0
  all-pill              2+ rules for button / a / input / .btn* and every one has a
                        radius >= 999px or 50%
  decorative-animation  an animation that repeats forever (infinite)
  low-contrast          a token text/background pair under WCAG AA 4.5:1:
                        text/surface, text-variant/surface, text/surface-variant,
                        on-brand/brand, error/surface (tokens --color-<role> in :root;
                        a pair with a missing token is skipped). The finding names the
                        nearest passing shade of the text color.
  small-target          min-block-size / min-height / block-size / height under
                        --min-target (default 44) px on button / a / input / .btn*
  placeholder-text      "lorem ipsum" in a text node
  same-tokens           (--directions) two directions with identical :root tokens
  same-layout           (--directions) two directions whose same-named screen has the
                        same tag skeleton (only token values differ)
"""
import argparse
import colorsys
import html.parser
import json
import re
import sys
from pathlib import Path

DECL = re.compile(r"([\w-]+)\s*:\s*([^;{}]+)")
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB = re.compile(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)")
PX = re.compile(r"(-?\d+(?:\.\d+)?)px")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
INTERACTIVE = re.compile(r"(^|[\s,>+~])(button|a|input)\b|\.btn")
PAIRS = [("text", "surface"), ("text-variant", "surface"), ("text", "surface-variant"),
         ("on-brand", "brand"), ("error", "surface")]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}


def to_rgb(value):
    m = HEX.search(value)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = RGB.search(value)
    return tuple(int(m.group(i)) for i in (1, 2, 3)) if m else None


def colors_in(value):
    out = []
    for m in re.finditer(r"#[0-9a-fA-F]{3,6}\b|rgba?\([^)]*\)", value):
        rgb = to_rgb(m.group())
        if rgb:
            out.append(rgb)
    return out


def luminance(rgb):
    def chan(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def nearest_passing(fg, bg, target=4.5):
    """Step fg's HSL lightness toward black and white in 1% steps; return the first pass."""
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in fg))
    for step in range(1, 101):
        for sign in (-1, 1):
            nl = l + sign * step / 100
            if 0 <= nl <= 1:
                rgb = tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, nl, s))
                if contrast(rgb, bg) >= target:
                    return "#%02X%02X%02X" % rgb
    return "#000000"


def is_indigo(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return 230 <= h * 360 <= 290 and s >= 0.5 and 0.15 < l < 0.9


def is_gray(rgb):
    return max(rgb) - min(rgb) < 16


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.css = []  # (line, text)
        self.texts = []  # (line, text)
        self.skeleton = []
        self.raw = None

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        self.skeleton.append(tag)
        style = dict(attrs).get("style")
        if style:
            self.css.append((line, f"x{{{style}}}"))
        if tag in ("style", "script"):
            self.raw = tag

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.raw = None
        if tag not in VOID:
            self.skeleton.append("/" + tag)

    def handle_data(self, data):
        line = self.getpos()[0]
        if self.raw == "style":
            self.css.append((line, data))
        elif self.raw is None and data.strip():
            self.texts.append((line, data))


def parse(path):
    p = Page()
    p.feed(Path(path).read_text(encoding="utf-8", errors="replace"))
    p.close()
    rules = []  # (line, selector, {prop: value})
    for start, css in p.css:
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for m in RULE.finditer(css):
            line = start + css.count("\n", 0, m.start(2))
            decls = {k.lower(): v.strip() for k, v in DECL.findall(m.group(2))}
            rules.append((line, m.group(1).strip(), decls))
    return p, rules


def tokens_of(rules):
    toks = {}
    for _, sel, decls in rules:
        if sel == ":root":
            toks.update({k: v for k, v in decls.items() if k.startswith("--")})
    return toks


def check_file(path, min_target, max_upper):
    page, rules = parse(path)
    hits = []
    add = lambda line, rule, text: hits.append((line, rule, text))
    glass, upper, inter = [], [], []
    for line, sel, d in rules:
        bg = d.get("background", "") + d.get("background-image", "")
        if "text" in (d.get("background-clip", ""), d.get("-webkit-background-clip", "")):
            add(line, "gradient-text", f"{sel} clips a background to text")
        if "gradient(" in bg and sum(is_indigo(c) for c in colors_in(bg)) >= 2:
            add(line, "default-ai-gradient", f"{sel}: {bg[:80]}")
        for prop in ("box-shadow", "text-shadow"):
            v = d.get(prop)
            if v:
                for part in re.split(r",(?![^(]*\))", v):
                    nums = [float(t.removesuffix("px")) for t in part.split()
                            if re.fullmatch(r"-?\d+(?:\.\d+)?(?:px)?", t)]
                    cols = colors_in(part)
                    if len(nums) >= 3 and nums[2] >= 24 and cols and not is_gray(cols[0]):
                        add(line, "colored-glow", f"{sel} {prop}: {part.strip()[:60]}")
        if "backdrop-filter" in d or "-webkit-backdrop-filter" in d:
            glass.append(line)
        spacing = re.match(r"\s*(-?\d*\.?\d+)", d.get("letter-spacing", ""))
        if d.get("text-transform") == "uppercase" and spacing and float(spacing.group(1)) > 0:
            upper.append(line)
        if "infinite" in d.get("animation", "") + d.get("animation-iteration-count", ""):
            add(line, "decorative-animation", f"{sel} animates forever")
        if INTERACTIVE.search(sel):
            r = d.get("border-radius")
            if r is not None:
                px = [float(n) for n in PX.findall(r)]
                inter.append((line, sel, bool(px and min(px) >= 999) or "50%" in r))
            for prop in ("min-block-size", "min-height", "block-size", "height"):
                px = PX.findall(d.get(prop, ""))
                if px and float(px[0]) < min_target:
                    add(line, "small-target", f"{sel} {prop}: {px[0]}px < {min_target}px")
    if len(glass) >= 2:
        add(glass[1], "glass-overuse", f"backdrop-filter in {len(glass)} rules")
    if len(upper) > max_upper:
        add(upper[max_upper], "tracked-uppercase",
            f"{len(upper)} rules use tracked uppercase (max {max_upper})")
    if len(inter) >= 2 and all(p for _, _, p in inter):
        add(inter[0][0], "all-pill", f"every interactive radius is a pill ({len(inter)} rules)")
    toks = tokens_of(rules)
    root_line = next((ln for ln, s, _ in rules if s == ":root"), 1)
    for fg_role, bg_role in PAIRS:
        fg, bg = toks.get(f"--color-{fg_role}"), toks.get(f"--color-{bg_role}")
        fg, bg = (to_rgb(fg) if fg else None), (to_rgb(bg) if bg else None)
        if fg and bg:
            ratio = contrast(fg, bg)
            if ratio < 4.5:
                add(root_line, "low-contrast",
                    f"--color-{fg_role} on --color-{bg_role} {ratio:.2f}:1 < 4.5:1; "
                    f"nearest passing: {nearest_passing(fg, bg)}")
    for line, text in page.texts:
        if EMOJI.search(text):
            add(line, "emoji-text", text.strip()[:80])
        if re.search(r"lorem\s+ipsum", text, re.I):
            add(line, "placeholder-text", text.strip()[:80])
    return [{"file": str(path), "line": ln, "rule": rule, "text": text}
            for ln, rule, text in sorted(hits)]


def check_directions(dirs):
    found = []
    info = []
    for d in dirs:
        screens = {}
        toks = {}
        for f in sorted(Path(d).glob("*.html")):
            page, rules = parse(f)
            screens[f.name] = page.skeleton
            toks.update(tokens_of(rules))
        info.append((Path(d), screens, toks))
    for i in range(len(info)):
        for j in range(i + 1, len(info)):
            (da, sa, ta), (db, sb, tb) = info[i], info[j]
            if ta and ta == tb:
                found.append({"file": str(db), "line": 1, "rule": "same-tokens",
                              "text": f"{da.name} and {db.name} use identical tokens"})
                continue
            for name in sorted(set(sa) & set(sb)):
                if sa[name] == sb[name]:
                    found.append({"file": str(db / name), "line": 1, "rule": "same-layout",
                                  "text": f"{da.name} and {db.name}: {name} has the same "
                                          "structure; only token values differ"})
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog=__doc__.split("\n\n", 1)[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="mockup HTML files")
    ap.add_argument("--directions", nargs="+", metavar="DIR",
                    help="direction folders to compare (same-tokens, same-layout)")
    ap.add_argument("--min-target", type=float, default=44, help="minimum target size in px (44)")
    ap.add_argument("--max-tracked-upper", type=int, default=3,
                    help="tracked-uppercase rules allowed (3)")
    args = ap.parse_args(argv)
    if not args.files and not args.directions:
        ap.print_usage(sys.stderr)
        print("design_check.py: give HTML files or --directions", file=sys.stderr)
        return 2
    missing = [p for p in args.files + (args.directions or []) if not Path(p).exists()]
    if missing:
        print(f"design_check.py: not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    findings = []
    for f in args.files:
        findings += check_file(f, args.min_target, args.max_tracked_upper)
    if args.directions:
        findings += check_directions(args.directions)
    print(json.dumps({"findings": findings}, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
