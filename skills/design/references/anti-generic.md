# Design session: not generic

The person asked for a design that is theirs, not one that looks like every AI-generated app. Every direction must pass the script and this review before they see it.

## What the script catches

`design_check.py` flags these; fix every one before showing (the one exception is below):

| Rule | What it means | Fix |
|---|---|---|
| `gradient-text` | text filled with a gradient | solid text color from the tokens |
| `default-ai-gradient` | indigo/violet gradient (the default AI look) | a flat brand color, or a tonal step from their palette |
| `colored-glow` | big colored glow shadows | a hairline border or a soft neutral shadow, per `elevation` |
| `glass-overuse` | frosted glass on several surfaces | solid surfaces; glass at most once, where it means something |
| `emoji-text` | emoji or sparkles as icons or labels | an icon from the named set, or nothing |
| `tracked-uppercase` | many small spaced-out capital labels | sentence case; one label style at most |
| `all-pill` | every button and link a pill | radii from the identity's shape language |
| `decorative-animation` | things that pulse or loop forever | no looping motion; motion only in response to an action |
| `low-contrast` | a text color too faint on its background | the nearest passing shade the finding names |
| `small-target` | buttons under 44 px | 44 px minimum (48 on Android-first) |
| `physical-direction` | left/right properties that break the RTL render | logical properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`) |
| `unparsed-token` | a color token the check can't read (e.g. `oklch()`) | write it as hex, `rgb()` or `hsl()` so contrast can be checked |
| `placeholder-text` | lorem ipsum | real content in their voice |
| `same-tokens` | two directions with identical tokens | make them really different (see `directions.md`) |
| `same-layout` | two directions that are one layout recolored | change what leads, grouping, type and shape |

**The exception: their colors.** When a `low-contrast` finding is on a color the person asked for, explain it plainly and show the nearest passing shade next to theirs. the person decides. If they keep theirs, keep it, add the pair to `accepted_contrast` in `identity.json`, pass `--accept <fg>/<bg>` on every later check, record it in `brief.md`, and note it in the summary.

## What only you can judge

Check each direction and fix before showing:

- **Does every choice trace back to the brief?** For each color, font, shape and layout decision, you can point to something they said or showed. "It looks modern" is not a reason.
- **Would this direction work for a different brand unchanged?** If yes, it's generic: find what is specific to them.
- **Is there one memorable detail per direction** that comes from their story (see `directions.md`)?
- **Are the three directions really different** in layout, type and shape, not just color?
- **Default-stack smell:** Inter or system UI everywhere with an indigo accent, a hero card with a big number, three equal feature cards, a "Get started" pill, a floating gradient blob. Replace with choices from the brief.
- **Fake polish:** badges ("New", "Pro", "🔥"), avatars of stock people, five-star ratings, fake testimonials, "Trusted by" logos. Remove; nothing goes in that the business didn't give you.
- **Copy:** in their voice, plain and specific ("Bread is out of the oven at seven"), never marketing filler ("Discover our curated selection", "Elevate your experience").
- **Their dislikes (`anti`)**: none of them appear.
