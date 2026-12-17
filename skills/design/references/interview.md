# Design session: the interview

Interview the person the way a good designer does on a first call: curious, specific, in their words. The goal is to understand the brand well enough to make the hundred small choices they'll never mention the way they would.

## How to ask

- Ask one question per message. Never send a list of questions or a form.
- Open questions first ("What should someone feel when they open it?"), with no example answers attached: their words carry intent your options can't. Offer concrete options only after they've described something, or when they say "you pick" / "I don't know".
- Build each question on their last answer ("You said 'unhurried'. Is that about the pace of the app, or how the shop feels?").
- Plain words. Ask through comparisons they can picture, never jargon: "soft and rounded like a pebble, or crisp and straight like a ruler?" instead of "what corner radius?"; "airy like a gallery, or packed like a market stall?" instead of "density".
- Say why you're asking when it isn't obvious ("I'm asking because it decides whether the home screen leads with today's bread or with your story.").
- play back what you heard in plain words after every 2–3 answers in the deep session, and once at the end of the quick session: "So far: a neighbourhood bakery for regulars on their way to work; warm, homemade, unhurried; creamy beige and crust brown; no purple. Anything wrong or missing?"
- "You decide" or "just pick" means: propose something concrete with a one-line reason, and move on.

## Ground to cover

Not a script. Cover what's missing, skip what they've already said.

- **What it is and who it's for.** What the app does, who uses it, what makes this business different from others like it.
- **The feeling.** three words a customer should feel. Ask what they'd hate it to feel like.
- **Brand colors they already have.** Always ask, even in the quick session: "Do you already have brand colors, in a logo, a brand guide, Figma color styles or hex codes?" If yes, ask for the file or the codes, then: "Should the app match them exactly, or are they a starting point I can adjust?" Exact colors are locked (SKILL.md section 2). Never assume either answer.
- **Colors.** Colors they love and hate, and why (often a memory: the paper bags, the shop sign). Other brand assets: sign, packaging. Ask for a photo or file; extract colors with `extract_palette.py` (see SKILL.md).
- **Places they admire or dislike.** Apps, sites, shops, cafés, magazines. Screenshots or URLs are welcome as mood inputs; take what they like about them (the calm, the type, the photos), never copied layouts, logos or assets.
- **Shape and density.** Soft or crisp, airy or packed, through comparisons.
- **Voice.** How they'd greet a customer at the door; formal or casual; words they'd never use. Ask for a sentence they'd actually say.
- **Languages.** Which languages the app ships in. Arabic, Hebrew, Persian or Urdu means right-to-left, which shapes the design from the start.
- **Platform.** Only when no project exists yet: phone app, website, or both. It goes to scaffold later. Store `answers.platform` as a list of scaffold IDs (`flutter`, `ios`, `android`, `kmp`, `react-native`, `react`, `vue`, `svelte`, `html`), not their words. Map "a mobile app" or "phone app" to `["flutter"]` unless they named a technology or a phone brand (iPhone only: `ios`; Android only: `android`); "website" to `["react"]`; "both" to both. Quote their words in `brief.md`.
- **Screens.** Which screens matter most. When they don't know, propose from the product (a food shop: home with today's items, and a product page).

## Quick session

5 questions at most, in this order unless their answers cover several at once: what it is and who it's for; three words for the feeling; colors: brand colors they already have and whether to match them exactly, then what they love and hate; languages; which screens (or accept your proposal). Fill the rest yourself as stated proposals in `brief.md`, and design 1–2 screens.

## Deep session

Cover all the ground above, playing back every 2–3 answers. Expect 10–15 questions. Design up to 4 screens.

## When they answer with features

People often answer a feeling or color question with what the app should do ("every evening they say if the child is absent, a daily report, a notification at pickup"). That's valuable: thank them, save each feature in `answers.features` as a short line in their words, and treat them as screens to design later (the first session designs 1–4 screens; the rest come with `--screens`). Then return to the question they skipped, or offer your proposal for it ("For the feeling, my proposal is calm, safe, on time"). When a feature is part of the screen you're designing (a daily question that belongs on the home screen), work it into that screen.

## When they're unsure

- "I don't know what I like": show, don't ask. Go to directions sooner with three clearly different takes, and learn from their reactions.
- Contradictions ("minimal" but "lots of info on the home screen"): name it kindly and ask which wins when they clash.
- A color pair that will be hard to read (light beige text on cream): say so in plain words now ("that pairing is hard to read for many people"), and suggest keeping beige as the background instead. They decide.

## Eval mode

Read every answer from `.sauces/eval-brief.md` (the "Session" line sets quick or deep). Do not ask anything. Missing answers become your stated proposals.
