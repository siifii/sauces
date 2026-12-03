<script lang="ts">
  import type { Snippet } from 'svelte'
  import '$lib/styles/tokens.css'

  let { children }: { children: Snippet } = $props()
</script>

{@render children()}

<style>
  :global(*, *::before, *::after) { box-sizing: border-box; }

  :global(body) {
    margin: 0;
    font-family: var(--font-body);
    font-size: var(--text-body);
    color: var(--color-text);
    background: var(--color-surface);
  }
</style>
