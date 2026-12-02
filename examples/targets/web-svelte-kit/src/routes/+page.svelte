<script lang="ts">
  import Button from '$lib/components/Button.svelte'
  import Card from '$lib/components/Card.svelte'
  import TextField from '$lib/components/TextField.svelte'
  import { t, tc } from '$lib/i18n/index.svelte'

  const openOrders = 2
  let query = $state('')
  const ordersBody = $derived(tc('home.ordersBody', openOrders))
</script>

<main class="screen">
  <h1 class="title">{t('home.title')}</h1>
  <p>{t('home.greeting', { name: 'Alex' })}</p>
  <TextField label={t('home.searchLabel')} type="search" bind:value={query} />
  <Card title={t('home.ordersTitle')}>
    {ordersBody}
    {#snippet action()}
      <Button>{#snippet children()}{t('home.viewOrders')}{/snippet}</Button>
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
