<template>
  <LoadError v-if="error" @retry="$emit('retry')" />
  <div v-else-if="loading && !loaded" class="loading">{{ t('common.loading') }}</div>
  <div
    v-else
    class="async-content"
    :class="{ 'is-reloading': loading }"
    :aria-busy="loading ? 'true' : 'false'"
  >
    <div class="async-content-body">
      <slot />
    </div>
    <div v-if="loading" class="reload-overlay" role="status">
      <span class="reload-spinner" aria-hidden="true"></span>
      <span class="sr-only">{{ t('common.loading') }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import LoadError from './LoadError.vue'
import { useI18n } from '../composables/useI18n'

const props = defineProps({
  loading: { type: Boolean, default: false },
  error: { type: [String, Boolean, Object], default: null }
})
defineEmits(['retry'])

const { t } = useI18n()

// The full-page loading state is only for the first load; later reloads keep
// the content mounted and dimmed.
const loaded = ref(false)
watch(
  () => [props.loading, props.error],
  ([isLoading, err]) => {
    if (!isLoading && !err) loaded.value = true
  },
  { immediate: true }
)
</script>

<style scoped>
.async-content { position: relative; }

.async-content-body { transition: opacity 0.15s ease; }
.is-reloading .async-content-body { opacity: 0.5; pointer-events: none; }

.reload-overlay {
  position: absolute;
  top: var(--space-4);
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-2);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 50%;
  box-shadow: var(--shadow-lg);
  z-index: 10;
}

.reload-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid var(--color-border);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: reload-spin 0.8s linear infinite;
}

@keyframes reload-spin { to { transform: rotate(360deg); } }

@media (prefers-reduced-motion: reduce) {
  .reload-spinner { animation-duration: 2s; }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: -1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
</style>
