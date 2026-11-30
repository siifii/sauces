<script setup lang="ts">
import { useId } from 'vue'

const props = withDefaults(defineProps<{ label: string; type?: string; id?: string }>(), {
  type: 'text',
  id: undefined,
})
const model = defineModel<string>({ default: '' })
const inputId = props.id ?? useId()
</script>

<template>
  <div class="field">
    <label class="label" :for="inputId">{{ label }}</label>
    <input :id="inputId" v-model="model" class="input" :type="type" />
  </div>
</template>

<style scoped>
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
