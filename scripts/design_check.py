#!/usr/bin/env python3
"""Check design-session mockups (plain HTML/CSS) for generic-AI tells, contrast and targets.

Stdlib only. Reads each HTML file's <style> blocks, style="" attributes and text nodes.
CSS values are checked after var() is resolved against the :root custom properties.
Prints {"findings": [{"file", "line", "rule", "text"}], "accepted": [...]}; exits 0
clean, 1 with findings, 2 on a usage error (no files, missing file, unknown --accept).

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
  all-pill              2+ rules whose subject is button / a / input / .btn / .button /
                        [role=button], every one with a radius >= 999px or 50%
  decorative-animation  an animation that repeats forever (infinite), except loading
                        indicators (selectors naming spinner, loader, loading, progress,
                        skeleton or busy, or [role=progressbar])
  low-contrast          a token text/background pair under WCAG AA 4.5:1:
                        text/surface, text-variant/surface, text/surface-variant,
                        on-brand/brand, error/surface. Light tokens come from :root
                        outside dark-scheme media; dark pairs (from
                        @media (prefers-color-scheme: dark) or a dark-theme :root) are
                        checked on their own and prefixed "dark:". A pair with a missing
                        token is skipped. The finding names the nearest passing shade of
                        the text color. --accept text/surface (repeatable) turns that
                        pair into an "accepted" note: the person kept their colors.
  unparsed-token        a --color-<role> used by a contrast pair whose value is not a hex,
                        rgb() or hsl() color (after var()), so contrast can't be checked
  small-target          min-block-size / min-height / block-size / height under
                        --min-target (default 44) px on an interactive subject (see
                        all-pill; checkbox/radio inputs and pseudo-elements excluded)
  physical-direction    margin/padding/border-left|right, left/right offsets, float or
                        clear left|right, text-align left|right (breaks the RTL render;
                        use logical properties)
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
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
PAIRS = [("text", "surface"), ("text-variant", "surface"), ("text", "surface-variant"),
         ("on-brand", "brand"), ("error", "surface")]
PAIR_NAMES = {f"{a}/{b}" for a, b in PAIRS}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}
VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*((?:[^()]|\([^()]*\))*))?\)")
LOADING = re.compile(r"spinner|loader|loading|progress|skeleton|busy", re.I)
CONTAINER = re.compile(r"-(row|group|bar|wrap|wrapper|list|container|area|grid|stack)$")
PHYSICAL_PROP = re.compile(r"^(?:(?:margin|padding)-(?:left|right)|border-(?:left|right)(?:-[\w-]+)?"
                           r"|left|right)$")


# ------------------------------------------------------------------ colors

def hsl_to_rgb(h, s, l):
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb((h % 360) / 360, l, s))


def to_rgb(value):
    """First color in value as (r, g, b): #rgb, #rrggbb, #rrggbbaa, rgb[a](), hsl[a](); else None."""
    if value is None:
        return None
    m = re.search(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b", value)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.search(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)", value)
    if m:
        return tuple(int(m.group(i)) for i in (1, 2, 3))
    m = re.search(r"hsla?\(\s*(-?[\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%", value)
    if m:
        return hsl_to_rgb(float(m.group(1)), float(m.group(2)) / 100, float(m.group(3)) / 100)
    return None


def colors_in(value):
    out = []
    for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?)\([^)]*\)", value):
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


# ------------------------------------------------------------------ parsing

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


def blank(m):
    return re.sub(r"[^\n]", " ", m.group())


def walk_css(css, start, end, media, out, base_line, text):
    """Append (line, selector, decls, media) for each rule in css[start:end]; recurse into @blocks."""
    i = start
    while i < end:
        j = css.find("{", i, end)
        if j < 0:
            return
        prelude = css[i:j].strip()
        depth, k = 1, j + 1
        while k < end and depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        if prelude.startswith("@"):
            walk_css(css, j + 1, k - 1, prelude, out, base_line, text)
        else:
            line = base_line + text.count("\n", 0, j + 1)
            decls = {p.lower(): v.strip() for p, v in DECL.findall(body)}
            out.append((line, prelude, decls, media))
        i = k


def parse(path):
    p = Page()
    p.feed(Path(path).read_text(encoding="utf-8", errors="replace"))
    p.close()
    rules = []
    for start, css in p.css:
        css = re.sub(r"/\*.*?\*/", blank, css, flags=re.S)
        css = re.sub(r"@[\w-]+[^{};]*;", blank, css)  # @import, @charset, @layer x;
        walk_css(css, 0, len(css), "", rules, start, css)
    return p, rules


def selector_parts(sel):
    return [s.strip() for s in sel.split(",") if s.strip()]


def is_dark(sel_part, media):
    return "prefers-color-scheme: dark" in media.replace("  ", " ") or "dark" in sel_part.lower()


def token_sets(rules):
    """(light, dark_overrides) custom properties from :root rules."""
    light, dark = {}, {}
    for _, sel, decls, media in rules:
        props = {k: v for k, v in decls.items() if k.startswith("--")}
        for part in selector_parts(sel):
            if not part.startswith(":root") and not part.startswith("[data-theme"):
                continue
            if is_dark(part, media):
                dark.update(props)
            elif part == ":root" and "prefers-color-scheme: dark" not in media:
                light.update(props)
    return light, dark


def resolve(value, toks, depth=0):
    """Substitute var(--x[, fallback]) from toks, up to 10 levels deep."""
    if depth > 10 or "var(" not in value:
        return value
    def sub(m):
        if m.group(1) in toks:
            return toks[m.group(1)]
        return m.group(2) if m.group(2) is not None else m.group()
    new = VAR.sub(sub, value)
    return value if new == value else resolve(new, toks, depth + 1)


def subject(part):
    """The compound selector a rule styles: the last one after any combinator."""
    return re.split(r"\s*[>+~]\s*|\s+", part.strip())[-1]


def interactive(sel):
    for part in selector_parts(sel):
        s = subject(part)
        if "::" in s or re.search(r"type=['\"]?(checkbox|radio|hidden)", s):
            continue
        if re.match(r"(button|a|input)(?![\w-])", s) or "role=button" in s.replace('"', "").replace("'", ""):
            return True
        for m in re.finditer(r"\.((?:btn|button)(?:-[\w-]+)?)(?![\w-])", s):
            if not CONTAINER.search(m.group(1)):
                return True
    return False


# ------------------------------------------------------------------ checks

def contrast_findings(toks, overridden, prefix, accept, add, accepted, line):
    for fg_role, bg_role in PAIRS:
        fk, bk = f"--color-{fg_role}", f"--color-{bg_role}"
        if fk not in toks or bk not in toks:
            continue
        if overridden is not None and fk not in overridden and bk not in overridden:
            continue
        fg, bg = to_rgb(resolve(toks[fk], toks)), to_rgb(resolve(toks[bk], toks))
        for key, rgb in ((fk, fg), (bk, bg)):
            if rgb is None:
                add(line, "unparsed-token", f"{prefix}{key}: {toks[key]} is not a hex, rgb() or hsl() color")
        if fg is None or bg is None:
            continue
        ratio = contrast(fg, bg)
        if ratio < 4.5:
            text = (f"{prefix}{fk} on {bk} {ratio:.2f}:1 < 4.5:1; "
                    f"nearest passing: {nearest_passing(fg, bg)}")
            if f"{fg_role}/{bg_role}" in accept:
                accepted.append({"line": line, "rule": "low-contrast", "text": text})
            else:
                add(line, "low-contrast", text)


def check_file(path, min_target, max_upper, accept=()):
    page, rules = parse(path)
    hits, accepted = [], []
    add = lambda line, rule, text: hits.append((line, rule, text))
    light, dark = token_sets(rules)
    glass, upper, inter = [], [], []
    seen_unparsed = set()
    for line, sel, raw, media in rules:
        d = {k: resolve(v, light) for k, v in raw.items()}
        bg = d.get("background", "") + " " + d.get("background-image", "")
        if "text" in (d.get("background-clip", ""), d.get("-webkit-background-clip", "")):
            add(line, "gradient-text", f"{sel} clips a background to text")
        if "gradient(" in bg and sum(is_indigo(c) for c in colors_in(bg)) >= 2:
            add(line, "default-ai-gradient", f"{sel}: {bg.strip()[:80]}")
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
        loops = "infinite" in d.get("animation", "") + d.get("animation-iteration-count", "")
        if loops and not LOADING.search(sel) and "progressbar" not in sel:
            add(line, "decorative-animation", f"{sel} animates forever")
        for prop, value in d.items():
            v = value.lower()
            if PHYSICAL_PROP.match(prop) or (prop in ("float", "clear", "text-align")
                                             and v.split()[0:1] in (["left"], ["right"])):
                add(line, "physical-direction", f"{sel} {prop}: {value} (use a logical property)")
        if interactive(sel):
            r = d.get("border-radius")
            if r is not None:
                px = [float(n) for n in re.findall(r"(-?\d+(?:\.\d+)?)px", r)]
                inter.append((line, bool(px and min(px) >= 999) or "50%" in r))
            for prop in ("min-block-size", "min-height", "block-size", "height"):
                px = re.match(r"\s*(\d+(?:\.\d+)?)px", d.get(prop, ""))
                if px and float(px.group(1)) < min_target:
                    add(line, "small-target", f"{sel} {prop}: {px.group(1)}px < {min_target:g}px")
    if len(glass) >= 2:
        add(glass[1], "glass-overuse", f"backdrop-filter in {len(glass)} rules")
    if len(upper) > max_upper:
        add(upper[max_upper], "tracked-uppercase",
            f"{len(upper)} rules use tracked uppercase (max {max_upper})")
    if len(inter) >= 2 and all(p for _, p in inter):
        add(inter[0][0], "all-pill", f"every interactive radius is a pill ({len(inter)} rules)")
    root_line = next((ln for ln, s, _, _ in rules if ":root" in s), 1)
    contrast_findings(light, None, "", accept, add, accepted, root_line)
    if dark:
        contrast_findings({**light, **dark}, dark, "dark: ", accept, add, accepted, root_line)
    for line, text in page.texts:
        if EMOJI.search(text):
            add(line, "emoji-text", text.strip()[:80])
        if re.search(r"lorem\s+ipsum", text, re.I):
            add(line, "placeholder-text", text.strip()[:80])
    unique = []
    for h in sorted(hits):
        if h[1] == "unparsed-token":
            if h[2] in seen_unparsed:
                continue
            seen_unparsed.add(h[2])
        unique.append(h)
    findings = [{"file": str(path), "line": ln, "rule": rule, "text": text} for ln, rule, text in unique]
    return findings, [dict(a, file=str(path)) for a in accepted]


def check_directions(dirs):
    found = []
    info = []
    for d in dirs:
        screens = {}
        toks = {}
        for f in sorted(Path(d).glob("*.html")):
            page, rules = parse(f)
            screens[f.name] = page.skeleton
            toks.update(token_sets(rules)[0])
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
    ap.add_argument("--accept", action="append", default=[], metavar="FG/BG",
                    help="a contrast pair the person chose to keep, e.g. text/surface")
    args = ap.parse_args(argv)
    if not args.files and not args.directions:
        ap.print_usage(sys.stderr)
        print("design_check.py: give HTML files or --directions", file=sys.stderr)
        return 2
    bad = [a for a in args.accept if a not in PAIR_NAMES]
    if bad:
        print(f"design_check.py: unknown --accept pair(s): {', '.join(bad)} "
              f"(one of {', '.join(sorted(PAIR_NAMES))})", file=sys.stderr)
        return 2
    missing = [p for p in args.files + (args.directions or []) if not Path(p).exists()]
    if missing:
        print(f"design_check.py: not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    findings, accepted = [], []
    for f in args.files:
        found, acc = check_file(f, args.min_target, args.max_tracked_upper, set(args.accept))
        findings += found
        accepted += acc
    if args.directions:
        findings += check_directions(args.directions)
    print(json.dumps({"findings": findings, "accepted": accepted}, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
