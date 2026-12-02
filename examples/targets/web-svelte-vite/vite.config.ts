import { svelte } from '@sveltejs/vite-plugin-svelte'
import { defineConfig } from 'vitest/config'

// https://vite.dev/config/
export default defineConfig({
  plugins: [svelte()],
  // Svelte 5 resolves its client runtime through the "browser" condition; jsdom tests need it.
  resolve: { conditions: ['browser'] },
  test: { environment: 'jsdom', globals: true },
})
