import ar from './locales/ar.json'
import en from './locales/en.json'

export const RTL_LOCALES = new Set(['ar', 'he', 'fa', 'ur'])

type Messages = typeof en
const catalogs: Record<string, Messages> = { en, ar }

export const i18n = $state({ locale: 'en' })

function lookup(locale: string, key: string): string | undefined {
  let node: unknown = catalogs[locale]
  for (const part of key.split('.')) {
    if (typeof node !== 'object' || node === null) return undefined
    node = (node as Record<string, unknown>)[part]
  }
  return typeof node === 'string' ? node : undefined
}

function message(key: string): string {
  return lookup(i18n.locale, key) ?? lookup('en', key) ?? key
}

function interpolate(text: string, params: Record<string, string | number>): string {
  return text.replace(/\{(\w+)\}/g, (_, name: string) => String(params[name] ?? ''))
}

// Arabic has six plural forms: zero | one | two | few | many | other.
function pluralIndex(count: number, forms: number): number {
  if (forms === 6) {
    if (count <= 2) return count
    const mod100 = count % 100
    if (mod100 >= 3 && mod100 <= 10) return 3
    return mod100 >= 11 ? 4 : 5
  }
  return count === 0 ? 0 : count === 1 ? 1 : 2
}

export function t(key: string, params: Record<string, string | number> = {}): string {
  return interpolate(message(key), params)
}

export function tc(key: string, count: number): string {
  const forms = message(key).split('|').map((form) => form.trim())
  return interpolate(forms[pluralIndex(count, forms.length)] ?? forms[forms.length - 1], { count })
}

export function setLocale(locale: string) {
  i18n.locale = locale
  // SvelteKit renders on the server too, where there is no document.
  if (typeof document !== 'undefined') {
    document.documentElement.lang = locale
    document.documentElement.dir = RTL_LOCALES.has(locale) ? 'rtl' : 'ltr'
  }
}
