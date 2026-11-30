<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import Button from '../components/Button/Button.vue'
import Card from '../components/Card/Card.vue'
import TextField from '../components/TextField/TextField.vue'

defineProps<{ name: string; openOrders: number }>()
defineEmits<{ viewOrders: [] }>()
const { t } = useI18n()
</script>

<template>
  <main class="screen">
    <h1 class="title">{{ t('home.title') }}</h1>
    <p>{{ t('home.greeting', { name }) }}</p>
    <TextField :label="t('home.searchLabel')" type="search" />
    <Card :title="t('home.ordersTitle')">
      {{ t('home.ordersBody', openOrders) }}
      <template #action>
        <Button @click="$emit('viewOrders')">{{ t('home.viewOrders') }}</Button>
      </template>
    </Card>
  </main>
</template>

<style scoped>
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
