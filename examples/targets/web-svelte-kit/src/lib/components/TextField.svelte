<script lang="ts">
  interface Props {
    label: string
    type?: string
    id?: string
    value?: string
    ltr?: boolean
  }

  const uid = $props.id()
  let { label, type = 'text', id, value = $bindable(''), ltr = false }: Props = $props()
  const inputId = $derived(id ?? `field-${uid}`)
</script>

<div class="field">
  <label class="label" for={inputId}>{label}</label>
  <input id={inputId} class="input" {type} bind:value dir={ltr ? 'ltr' : undefined} />
</div>

<style>
  .field { display: flex; flex-direction: column; gap: var(--space-1); }

  .label { font-size: 12px; color: var(--color-text-variant); }

  .input {
    min-block-size: 48px;
    padding-inline: var(--space-4);
    border: 1px solid var(--color-outline);
    border-radius: var(--radius-m);
    font: inherit;
    color: var(--color-text);
    background: var(--color-surface);
  }

  .input:focus-visible { outline: 2px solid var(--color-brand); outline-offset: 1px; }
</style>
