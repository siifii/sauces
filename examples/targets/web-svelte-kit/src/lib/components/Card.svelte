<script lang="ts">
  import type { Snippet } from 'svelte'

  interface Props {
    title: string
    children: Snippet
    action?: Snippet
  }

  let { title, children, action }: Props = $props()
</script>

<section class="card">
  <h2 class="title">{title}</h2>
  <div class="body">{@render children()}</div>
  {@render action?.()}
</section>

<style>
  .card {
    padding: var(--space-4);
    padding-left: 16px;
    border-radius: var(--radius-m);
    background: var(--color-surface-variant);
  }

  .title {
    margin: 0;
    font-size: 18px;
    color: var(--color-text);
  }

  .body {
    margin-block-start: var(--space-2);
    color: var(--color-text-variant);
  }
</style>
