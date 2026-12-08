# Build web-vue

## Tokens
Follow the project's token system; never add a second one. New values go where tokens already live: the Tailwind v4 `@theme` block in the global CSS, Tailwind v3 `theme.extend` in `tailwind.config.*`, UnoCSS `theme` in `uno.config.*`, or the CSS custom-property token file. Components consume tokens only (`bg-brand`, `var(--color-brand)`); an arbitrary-value color class (`bg-[#3D5AFE]`) is a hard-coded color. Use `rem` or the project's spacing scale, never fixed frame pixels for layout.

## Components
`<script setup lang="ts">` single-file components, typed `defineProps` and `defineEmits` (the `defineProps<{ … }>()` / `defineEmits<{ … }>()` generic form, or `withDefaults` for defaults), slots for composable content, defaults kept when extending. Semantic elements first: `button` for actions, `a`/`router-link`/`NuxtLink` for navigation, `label` tied to every field (`for`/`id` or a wrapping label), `fieldset`/`legend` for groups, headings by document level, not by size. ARIA only where HTML has nothing. Reuse the project's UI kit (Vuetify, PrimeVue, Element Plus, shadcn-vue) when it matches; extend, wrap or ask before touching a user component. Never absolute-position content to copy a frame.

## Responsive
Build mobile-first from the narrowest designed width. Turn each `plan.breakpoints[]` entry into a `min-width` rule in the project's form: Tailwind variants (`md:`, or a custom screen added in `@theme --breakpoint-*` / v3 `screens` when the plan says so), or a scoped-style `@media (min-width: …)`. Use a container query (`@container`) only when the project already uses them or a component must adapt to its slot. With one design width: a fluid layout with max-width containers only.

## Previews and tests
When Storybook is already configured in the project (`.storybook/` or `@storybook/*` dependency), add a CSF3 story file beside each new component and screen (`*.stories.ts`, using `satisfies Meta<typeof Component>` and `type Story = StoryObj<typeof meta>`), with one named export per design state and strings from the project's i18n setup. Never install Storybook when the project does not use it. With the project's runner (Vitest) and Vue Test Utils, mount each design state of the screen view through props (`mount(ScreenView, { props: { ... } })`), query by role and label (`@testing-library/vue` when installed, otherwise `wrapper.find`), and render once in a right-to-left locale asserting `dir="rtl"`. A Vue Test Utils mount is a test, not visual verification.

## Strings
Use the project's i18n library and its real catalogs: vue-i18n `t()` / `$t()` with `locales/<locale>.json` and the `useI18n()` composable, or `@nuxtjs/i18n` with the same catalogs and `useI18n()`/`$t`. Keys by feature and meaning. Plurals and placeholders in that library's format (vue-i18n pluralization rules, ICU when `@intlify/core` message compiler is configured). Other locales get the source value and an entry in `.sauces/todos.json` (JSON catalogs can't hold comments; a translate comment goes in the catalog only when it is YAML or JS/TS); never invent a translation. With no i18n library, put copy in a typed per-feature constants module and leave a `TODO(sauces)` to adopt vue-i18n (Vite) or `@nuxtjs/i18n` (Nuxt), whichever the plan recommends. Values that are always written left to right (email, URL, phone number, password, codes) stay left to right inside an RTL layout, while their label and placeholder stay localized and the field keeps the layout's start alignment. Set `dir="ltr"` on those inputs and keep them start-aligned in RTL (`[dir="rtl"] input[dir="ltr"] { text-align: right; }`, or the project's RTL utility).

## Assets
Reuse the project's icon library (when installed) or an inline SVG component with `currentColor`. `currentColor` is for single-color icons; a multi-color logo or illustration keeps the fills it was drawn with. Raster images: Nuxt's `<NuxtImg>` in Nuxt, `<img>` elsewhere, always with `width`, `height` and `alt` (`alt=""` when decorative). Mirror directional icons in RTL (`rtl:-scale-x-100` or a `[dir="rtl"]` rule in scoped styles).

## State
Follow the existing pattern (Pinia store, Vuex, or local `ref`/`reactive`/composables). The screen is a presentational `<Name>View.vue` that takes state as props, so every design state can be rendered by passing props. Wire it to its route: Nuxt `pages/<route>.vue` (file-based routing) or the existing `vue-router` route definition. Leave unknown behavior as `TODO(sauces)`.

## Folders
Follow the project: `components/`, `src/components/<Name>/`, `components/ui/` for kit primitives, feature folders when they exist. Route files stay in `pages/` (Nuxt) or the router's configured folder; shared components stay outside the route tree.

## Checks
Use the lockfile's package manager (`npm ci`, `pnpm install --frozen-lockfile`, `yarn install --immutable`, `bun install --frozen-lockfile`). Run the existing `lint`, `vue-tsc --noEmit` (or the installed `typecheck` script) when TypeScript is configured, `test` and `build` (`vite build` / `nuxt build`) scripts. Run `lint_generated.py --platform web-vue` over the files you created or changed, with `--allow-colors` for the token files only: the `@theme` CSS file, `tailwind.config.*`, `uno.config.*`, or the CSS custom-property token file.

## Don't
Never add Tailwind, a UI kit, a router or a framework the project does not use unless the plan approved it. No inline `style` for design values, no hard-coded colors or strings, no physical `left`/`right`/`ml-*`/`pl-*`/`text-left` (use `ms-*`, `me-*`, `ps-*`, `pe-*`, `start-*`, `end-*`, `text-start`, logical CSS properties). No clickable `div`s with a bare `@click`, unlabelled inputs, or fixed-pixel frame layouts.
