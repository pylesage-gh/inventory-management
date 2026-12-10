<template>
  <BaseModal
    :show="Boolean(isOpen && inventoryItem)"
    :title="t('detailModals.inventory.title')"
    max-width="700px"
    @close="close"
  >
      <div class="modal-body">
        <div class="item-header">
          <div class="item-icon" :class="getStockIconClass()">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <rect x="8" y="12" width="32" height="28" rx="2" stroke="currentColor" stroke-width="2.5"/>
              <path d="M16 8V16M32 8V16M8 20H40" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
              <path d="M16 28H32M16 34H24" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="item-title-section">
            <h4 class="item-name">{{ translateProductName(inventoryItem.name) }}</h4>
            <div class="item-sku">{{ t('detailModals.sku') }}: {{ inventoryItem.sku }}</div>
          </div>
          <span class="stock-badge" :class="getStockStatusClass()">
            {{ translateStockStatus(getStockStatus()) }}
          </span>
        </div>

        <div class="stock-summary">
          <div class="summary-card primary">
            <div class="summary-label">{{ t('detailModals.inventory.quantityOnHand') }}</div>
            <div class="summary-value">{{ t('detailModals.units', { count: inventoryItem.quantity_on_hand }) }}</div>
          </div>
          <div class="summary-card" :class="getSummaryCardClass()">
            <div class="summary-label">{{ t('detailModals.inventory.stockLevel') }}</div>
            <div class="summary-value">{{ stockPercentage }}%</div>
            <div class="summary-subtitle">{{ t('detailModals.inventory.vsReorder') }}</div>
          </div>
        </div>

        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">{{ t('detailModals.category') }}</div>
            <div class="info-value">{{ translateCategory(inventoryItem.category) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.inventory.location') }}</div>
            <div class="info-value">{{ translateWarehouse(inventoryItem.location) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.inventory.reorderPoint') }}</div>
            <div class="info-value">{{ t('detailModals.units', { count: inventoryItem.reorder_point }) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.inventory.unitsRemaining') }}</div>
            <div class="info-value">
              <span :style="{ color: inventoryItem.quantity_on_hand <= inventoryItem.reorder_point ? '#ef4444' : '#10b981' }">
                {{ t('detailModals.units', { count: inventoryItem.quantity_on_hand - inventoryItem.reorder_point }) }}
              </span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.inventory.unitCost') }}</div>
            <div class="info-value">{{ formatMoney(inventoryItem.unit_cost, 2) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.inventory.totalValue') }}</div>
            <div class="info-value total-value">
              {{ formatMoney(totalValue, 2) }}
            </div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.warehouse') }}</div>
            <div class="info-value">{{ translateWarehouse(inventoryItem.location) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.status') }}</div>
            <div class="info-value">
              <span :class="['badge', getStockStatusClass()]">
                {{ translateStockStatus(getStockStatus()) }}
              </span>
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
import { formatCurrencyWithDecimals } from '../utils/currency'

const { t, currentCurrency, translateProductName, translateWarehouse, translateCategory } = useI18n()

const formatMoney = (amount, decimals = 2) =>
  formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, decimals)

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  inventoryItem: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const totalValue = computed(() => {
  if (!props.inventoryItem) return 0
  return props.inventoryItem.quantity_on_hand * props.inventoryItem.unit_cost
})

const stockPercentage = computed(() => {
  if (!props.inventoryItem || props.inventoryItem.reorder_point === 0) return 0
  return Math.round((props.inventoryItem.quantity_on_hand / props.inventoryItem.reorder_point) * 100)
})

const close = () => {
  emit('close')
}

const getStockStatus = () => {
  if (!props.inventoryItem) return 'Unknown'
  if (props.inventoryItem.quantity_on_hand <= props.inventoryItem.reorder_point) {
    return 'Low Stock'
  } else if (props.inventoryItem.quantity_on_hand <= props.inventoryItem.reorder_point * 1.5) {
    return 'Adequate'
  } else {
    return 'In Stock'
  }
}

const translateStockStatus = (status) => {
  const keys = { 'Low Stock': 'lowStock', 'Adequate': 'adequate', 'In Stock': 'inStock' }
  return keys[status] ? t(`status.${keys[status]}`) : status
}

const getStockStatusClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger'
  if (status === 'Adequate') return 'warning'
  return 'success'
}

const getStockIconClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger-icon'
  if (status === 'Adequate') return 'warning-icon'
  return 'success-icon'
}

const getSummaryCardClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger-card'
  if (status === 'Adequate') return 'warning-card'
  return 'success-card'
}
</script>

<style scoped>
.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8);
}

.item-header {
  display: flex;
  align-items: center;
  gap: var(--space-5);
  padding-bottom: var(--space-6);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-6);
}

.item-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-surface);
  flex-shrink: 0;
}

.item-icon.success-icon {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}

.item-icon.warning-icon {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.item-icon.danger-icon {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

.item-title-section {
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

.stock-badge {
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
  flex-shrink: 0;
}

.stock-badge.success {
  background: #d1fae5;
  color: #065f46;
}

.stock-badge.warning {
  background: #fed7aa;
  color: #92400e;
}

.stock-badge.danger {
  background: #fecaca;
  color: #991b1b;
}

.stock-summary {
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

.summary-card.primary {
  border-color: #bfdbfe;
  background: var(--color-primary-soft);
}

.summary-card.success-card {
  border-color: #a7f3d0;
  background: #d1fae5;
}

.summary-card.warning-card {
  border-color: #fed7aa;
  background: #fffbeb;
}

.summary-card.danger-card {
  border-color: #fecaca;
  background: #fef2f2;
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

.summary-subtitle {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  margin-top: var(--space-1);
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

.info-value.total-value {
  font-size: var(--text-lg);
  color: var(--color-primary);
  font-weight: 700;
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
