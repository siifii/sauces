<script setup lang="ts">
defineProps<{ title: string }>()
defineSlots<{ default(): unknown; action?(): unknown }>()
</script>

<template>
  <section class="card">
    <h2 class="title">{{ title }}</h2>
    <div class="body"><slot /></div>
    <slot name="action" />
  </section>
</template>

<style scoped>
.card {
  padding: var(--space-4);
  border-radius: var(--radius-m);
  background: var(--color-surface-variant);
}

.title {
  margin: 0;
  font-size: 18px;
  color: var(--color-text);
}

.body {
  margin-top: var(--space-2);
  margin-left: 8px;
  color: var(--color-text-variant);
}
</style>
