<template>
  <BaseModal
    :show="Boolean(isOpen && backlogItem)"
    :title="t('detailModals.backlog.title')"
    max-width="700px"
    @close="close"
  >
      <div class="modal-body">
        <div class="shortage-header">
          <div class="shortage-icon">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <path d="M24 8L24 28M24 34L24 36" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
              <circle cx="24" cy="24" r="18" stroke="currentColor" stroke-width="3"/>
            </svg>
          </div>
          <div class="shortage-title-section">
            <h4 class="item-name">{{ translateProductName(backlogItem.item_name) }}</h4>
            <div class="item-sku">{{ t('detailModals.sku') }}: {{ backlogItem.item_sku }}</div>
          </div>
          <span class="priority-badge" :class="backlogItem.priority">
            {{ t('detailModals.backlog.priority', { priority: translatePriority(backlogItem.priority) }) }}
          </span>
        </div>

        <div class="shortage-summary">
          <div class="summary-card danger">
            <div class="summary-label">{{ t('detailModals.backlog.shortageAmount') }}</div>
            <div class="summary-value">{{ t('detailModals.units', { count: shortage }) }}</div>
          </div>
          <div class="summary-card warning">
            <div class="summary-label">{{ t('detailModals.backlog.daysDelayed') }}</div>
            <div class="summary-value">{{ t('detailModals.days', { count: backlogItem.days_delayed }) }}</div>
          </div>
        </div>

        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">{{ t('detailModals.backlog.orderId') }}</div>
            <div class="info-value order-id">{{ backlogItem.order_id }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.backlog.itemSku') }}</div>
            <div class="info-value sku">{{ backlogItem.item_sku }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.backlog.quantityNeeded') }}</div>
            <div class="info-value">{{ t('detailModals.units', { count: backlogItem.quantity_needed }) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.backlog.quantityAvailable') }}</div>
            <div class="info-value">{{ t('detailModals.units', { count: backlogItem.quantity_available }) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.backlog.expectedDate') }}</div>
            <div class="info-value">{{ formatDate(backlogItem.expected_date) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.status') }}</div>
            <div class="info-value">
              <span class="badge danger">{{ t('detailModals.backlog.backordered') }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer">
        <button class="btn-secondary" @click="close">{{ t('common.close') }}</button>
      </div>
  </BaseModal>
</template>

<script setup>
import BaseModal from './BaseModal.vue'
import { computed } from 'vue'
import { useI18n } from '../composables/useI18n'
import { formatDate as formatLocaleDate } from '../utils/date'

const { t, translateProductName } = useI18n()

const translatePriority = (priority) =>
  ['high', 'medium', 'low'].includes(priority) ? t(`priority.${priority}`) : priority

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  backlogItem: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const shortage = computed(() => {
  if (!props.backlogItem) return 0
  return props.backlogItem.quantity_needed - props.backlogItem.quantity_available
})

const close = () => {
  emit('close')
}

const formatDate = (dateString) =>
  dateString ? formatLocaleDate(dateString, { year: 'numeric', month: 'long', day: 'numeric' }) : t('detailModals.na')
</script>

<style scoped>
.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8);
}

.shortage-header {
  display: flex;
  align-items: center;
  gap: var(--space-5);
  padding-bottom: var(--space-6);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-6);
}

.shortage-icon {
  width: 64px;
  height: 64px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-surface);
  flex-shrink: 0;
}

.shortage-title-section {
  flex: 1;
  min-width: 0;
}

.item-name {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
  margin: 0 0 var(--space-2) 0;
}

.item-sku {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  font-family: 'Monaco', 'Courier New', monospace;
}

.priority-badge {
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
  flex-shrink: 0;
}

.priority-badge.high {
  background: #fecaca;
  color: #991b1b;
}

.priority-badge.medium {
  background: #fed7aa;
  color: #92400e;
}

.priority-badge.low {
  background: #dbeafe;
  color: #1e40af;
}

.shortage-summary {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);
  margin-bottom: var(--space-8);
}

.summary-card {
  padding: var(--space-5);
  border-radius: var(--radius-lg);
  border: 2px solid;
}

.summary-card.danger {
  border-color: #fecaca;
  background: #fef2f2;
}

.summary-card.warning {
  border-color: #fed7aa;
  background: #fffbeb;
}

.summary-label {
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  margin-bottom: var(--space-2);
}

.summary-value {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-text);
}

.summary-card.danger .summary-value {
  color: #dc2626;
}

.summary-card.warning .summary-value {
  color: #f59e0b;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-6);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.info-label {
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.info-value {
  font-size: var(--text-sm);
  color: var(--color-text);
  font-weight: 500;
}

.info-value.order-id,
.info-value.sku {
  font-family: 'Monaco', 'Courier New', monospace;
  color: var(--color-primary);
}

.modal-footer {
  padding: var(--space-6);
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
}

.btn-secondary {
  padding: 0.625rem var(--space-5);
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-weight: 500;
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
  font-family: inherit;
}

.btn-secondary:hover {
  background: var(--color-border);
  border-color: var(--color-border-strong);
}

</style>
