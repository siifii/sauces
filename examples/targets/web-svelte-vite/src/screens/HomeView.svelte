<script lang="ts">
  import Button from '../components/Button/Button.svelte'
  import Card from '../components/Card/Card.svelte'
  import TextField from '../components/TextField/TextField.svelte'
  import { t, tc } from '../i18n/index.svelte'

  interface Props {
    name: string
    openOrders: number
    onViewOrders?: () => void
  }

  let { name, openOrders, onViewOrders }: Props = $props()
  let query = $state('')
  const ordersBody = $derived(tc('home.ordersBody', openOrders))
</script>

<main class="screen">
  <h1 class="title">{t('home.title')}</h1>
  <p>{t('home.greeting', { name })}</p>
  <TextField label={t('home.searchLabel')} type="search" bind:value={query} />
  <Card title={t('home.ordersTitle')}>
    {ordersBody}
    {#snippet action()}
      <Button onclick={() => onViewOrders?.()}>{#snippet children()}{t('home.viewOrders')}{/snippet}</Button>
    {/snippet}
  </Card>
</main>

<style>
  .screen {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    max-inline-size: 480px;
    margin-inline: auto;
    padding: var(--space-6) var(--space-4);
  }

  .title { margin: 0; font-size: var(--text-title); }
</style>
