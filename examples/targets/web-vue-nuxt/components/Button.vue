<script setup lang="ts">
withDefaults(defineProps<{ type?: 'button' | 'submit' | 'reset'; disabled?: boolean }>(), {
  type: 'button',
  disabled: false,
})
defineEmits<{ click: [event: MouseEvent] }>()
defineSlots<{ default(): unknown }>()
</script>

<template>
  <button :type="type" :disabled="disabled" class="button" @click="$emit('click', $event)">
    <slot />
  </button>
</template>

<style scoped>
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
