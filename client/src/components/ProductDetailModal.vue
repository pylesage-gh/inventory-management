<template>
  <BaseModal
    :show="Boolean(isOpen && product)"
    :title="t('detailModals.product.title')"
    max-width="700px"
    @close="close"
  >
      <div class="modal-body">
        <div class="product-header">
          <div class="product-icon">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <rect x="8" y="12" width="32" height="28" rx="2" stroke="currentColor" stroke-width="2.5"/>
              <path d="M16 8V16M32 8V16M8 20H40" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="product-title-section">
            <h4 class="product-name">{{ translateProductName(product.name) }}</h4>
            <div class="product-sku">{{ t('detailModals.sku') }}: {{ product.sku }}</div>
          </div>
          <span class="stock-badge" :class="getStockBadgeClass(product.stockLevel)">
            {{ translateStockLevel(product.stockLevel) }}
          </span>
        </div>

        <div class="info-grid">
          <div class="info-item">
            <div class="info-label">{{ t('detailModals.category') }}</div>
            <div class="info-value">{{ translateCategory(product.category) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.warehouse') }}</div>
            <div class="info-value">{{ translateWarehouse(product.warehouse) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.unitsOrdered') }}</div>
            <div class="info-value">{{ product.unitsOrdered }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.totalRevenue') }}</div>
            <div class="info-value">{{ formatMoney(product.revenue, 2) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.currentStock') }}</div>
            <div class="info-value">{{ formatUnits(product.quantityOnHand) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.reorderPoint') }}</div>
            <div class="info-value">{{ formatUnits(product.reorderPoint) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.firstOrderDate') }}</div>
            <div class="info-value">{{ formatDate(product.firstOrderDate) }}</div>
          </div>

          <div class="info-item">
            <div class="info-label">{{ t('detailModals.product.stockStatus') }}</div>
            <div class="info-value">
              <span :class="['badge', getStockBadgeClass(product.stockLevel)]">
                {{ translateStockLevel(product.stockLevel) }}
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
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'
import { formatDate as formatLocaleDate } from '../utils/date'

const { t, currentCurrency, translateProductName, translateWarehouse, translateCategory } = useI18n()

const formatUnits = (n) =>
  n === null || n === undefined ? '-' : t('detailModals.units', { count: n })

const translateStockLevel = (level) => {
  const keys = { 'In Stock': 'status.inStock', 'Low Stock': 'status.lowStock', 'Out of Stock': 'detailModals.product.outOfStock' }
  return keys[level] ? t(keys[level]) : level
}

const formatMoney = (amount, decimals = 2) =>
  formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, decimals)

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  product: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const close = () => {
  emit('close')
}

const formatDate = (dateString) =>
  dateString ? formatLocaleDate(dateString, { year: 'numeric', month: 'long', day: 'numeric' }) : t('detailModals.na')

const getStockBadgeClass = (stockLevel) => {
  if (stockLevel === 'In Stock') return 'success'
  if (stockLevel === 'Low Stock') return 'warning'
  if (stockLevel === 'Out of Stock') return 'danger'
  return 'info'
}
</script>

<style scoped>
.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8);
}

.product-header {
  display: flex;
  align-items: center;
  gap: var(--space-5);
  padding-bottom: var(--space-6);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: var(--space-8);
}

.product-icon {
  width: 64px;
  height: 64px;
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary) 100%);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-surface);
  flex-shrink: 0;
}

.product-title-section {
  flex: 1;
  min-width: 0;
}

.product-name {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
  margin: 0 0 var(--space-2) 0;
}

.product-sku {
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
