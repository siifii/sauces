<script lang="ts">
  import type { Snippet } from 'svelte'

  interface Props {
    type?: 'button' | 'submit' | 'reset'
    disabled?: boolean
    onclick?: (event: MouseEvent) => void
    children: Snippet
  }

  let { type = 'button', disabled = false, onclick, children }: Props = $props()
</script>

<button {type} {disabled} class="button" {onclick}>
  {@render children()}
</button>

<style>
  .button {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-block-size: 48px;
    padding-inline: var(--space-6);
    border: none;
    border-radius: var(--radius-m);
    background: var(--color-brand);
    color: var(--color-on-brand);
    font: inherit;
    font-weight: 600;
    cursor: pointer;
  }

  .button:disabled { opacity: 0.6; cursor: default; }
</style>
