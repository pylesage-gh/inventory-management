<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="show"
        class="modal-overlay"
        :class="`variant-${variant}`"
        @click="close"
        @keydown="onKeydown"
      >
        <div
          ref="dialogRef"
          class="modal-container"
          :style="{ maxWidth }"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="titleId"
          tabindex="-1"
          @click.stop
        >
          <div class="modal-header">
            <h3 :id="titleId" class="modal-title">{{ title }}</h3>
            <button type="button" class="close-button" :aria-label="t('common.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
let uid = 0
let scrollLocks = 0
let savedOverflow = ''
</script>

<script setup>
import { ref, watch, nextTick, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'

const props = defineProps({
  show: { type: Boolean, default: false },
  title: { type: String, default: '' },
  maxWidth: { type: String, default: '600px' },
  // 'default' or 'tasks' (keeps the Tasks modal's original header and z-index)
  variant: { type: String, default: 'default' }
})
const emit = defineEmits(['close'])

const { t } = useI18n()
const titleId = `modal-title-${++uid}`
const dialogRef = ref(null)

let opener = null
let locked = false

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

const getFocusable = () =>
  dialogRef.value
    ? Array.from(dialogRef.value.querySelectorAll(FOCUSABLE)).filter(el => el.offsetParent !== null || el === document.activeElement)
    : []

const lockScroll = () => {
  if (locked) return
  locked = true
  if (scrollLocks++ === 0) {
    savedOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
  }
}

const unlockScroll = () => {
  if (!locked) return
  locked = false
  if (--scrollLocks === 0) document.body.style.overflow = savedOverflow
}

const close = () => emit('close')

const onKeydown = (event) => {
  if (event.key === 'Escape') {
    event.stopPropagation()
    close()
    return
  }
  if (event.key !== 'Tab') return
  const items = getFocusable()
  if (!items.length) {
    event.preventDefault()
    dialogRef.value?.focus()
    return
  }
  const first = items[0]
  const last = items[items.length - 1]
  const active = document.activeElement
  if (event.shiftKey && (active === first || active === dialogRef.value)) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && active === last) {
    event.preventDefault()
    first.focus()
  }
}

const restoreFocus = () => {
  const target = opener
  opener = null
  if (target && document.contains(target)) target.focus()
}

watch(
  () => props.show,
  async (isShown, wasShown) => {
    if (isShown) {
      opener = document.activeElement
      lockScroll()
      await nextTick()
      const items = getFocusable()
      ;(items[0] || dialogRef.value)?.focus()
    } else if (wasShown) {
      unlockScroll()
      restoreFocus()
    }
  },
  { immediate: true }
)

onBeforeUnmount(() => {
  if (props.show) {
    unlockScroll()
    restoreFocus()
  }
})
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: var(--space-4);
}

.modal-container {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.modal-container:focus { outline: none; }

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-6);
  border-bottom: 1px solid var(--color-border);
}

.modal-title {
  font-size: var(--text-lg);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
  margin: 0;
}

.close-button {
  background: none;
  border: none;
  color: var(--color-text-muted);
  cursor: pointer;
  padding: var(--space-2);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
}

.close-button:hover {
  background: var(--color-surface-muted);
  color: var(--color-text);
}

.close-button:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

/* Tasks modal keeps its original, roomier header */
.variant-tasks { z-index: 1000; padding: 0; }
.variant-tasks .modal-container { width: 90%; max-height: 85vh; }
.variant-tasks .modal-header { padding: var(--space-6) var(--space-8); border-bottom-width: 2px; }
.variant-tasks .modal-title { font-size: var(--text-xl); font-weight: 600; letter-spacing: normal; }

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}
</style>
