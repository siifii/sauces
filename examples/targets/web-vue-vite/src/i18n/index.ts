import { watch } from 'vue'
import { createI18n } from 'vue-i18n'
import ar from './locales/ar.json'
import en from './locales/en.json'

export const RTL_LOCALES = ['ar']

// Arabic has six plural forms: zero | one | two | few | many | other.
function arabicPlural(choice: number): number {
  if (choice === 0) return 0
  if (choice === 1) return 1
  if (choice === 2) return 2
  const mod100 = choice % 100
  if (mod100 >= 3 && mod100 <= 10) return 3
  if (mod100 >= 11) return 4
  return 5
}

export const i18n = createI18n({
  legacy: false,
  locale: 'en',
  fallbackLocale: 'en',
  messages: { en, ar },
  pluralRules: { ar: arabicPlural },
})

function applyDirection(locale: string) {
  document.documentElement.lang = locale
  document.documentElement.dir = RTL_LOCALES.includes(locale) ? 'rtl' : 'ltr'
}

applyDirection(i18n.global.locale.value)
watch(i18n.global.locale, applyDirection)
