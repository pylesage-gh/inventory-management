<template>
  <div class="load-error" role="alert">
    <p class="load-error-message">{{ t('errors.loadFailed') }}</p>
    <button type="button" class="load-error-retry" @click="$emit('retry')">
      {{ t('errors.retry') }}
    </button>
  </div>
</template>

<script setup>
import { useI18n } from '../composables/useI18n'

defineEmits(['retry'])
const { t } = useI18n()
</script>

<style scoped>
.load-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
  padding: var(--space-8);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  text-align: center;
}

.load-error-message {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
}

.load-error-retry {
  padding: var(--space-2) var(--space-5);
  background: var(--color-primary);
  color: var(--color-on-primary);
  border: none;
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  cursor: pointer;
}

.load-error-retry:hover { opacity: 0.9; }

.load-error-retry:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}
</style>
