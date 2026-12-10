<template>
  <BaseModal
    :show="Boolean(isOpen && costData)"
    :title="t('detailModals.cost.title', { month: translateMonth(costData?.month) })"
    @close="close"
  >
      <div class="modal-body">
        <div class="cost-summary">
          <div class="summary-card total">
            <div class="summary-label">{{ t('detailModals.cost.totalCosts') }}</div>
            <div class="summary-value">{{ formatMoney(totalCosts, 2) }}</div>
          </div>
        </div>

        <div class="cost-breakdown">
          <div class="cost-item procurement">
            <div class="cost-header">
              <div class="cost-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <rect x="4" y="6" width="16" height="14" rx="2" stroke="currentColor" stroke-width="2"/>
                  <path d="M8 6V4M16 6V4M4 10H20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="cost-info">
                <div class="cost-name">{{ t('detailModals.cost.procurement') }}</div>
                <div class="cost-amount">{{ formatMoney(costData.procurement, 2) }}</div>
              </div>
            </div>
            <div class="cost-percentage">{{ t('detailModals.cost.ofTotal', { percent: getProcurementPercentage() }) }}</div>
          </div>

          <div class="cost-item operational">
            <div class="cost-header">
              <div class="cost-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="2"/>
                  <path d="M12 8V12L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="cost-info">
                <div class="cost-name">{{ t('detailModals.cost.operational') }}</div>
                <div class="cost-amount">{{ formatMoney(costData.operational, 2) }}</div>
              </div>
            </div>
            <div class="cost-percentage">{{ t('detailModals.cost.ofTotal', { percent: getOperationalPercentage() }) }}</div>
          </div>

          <div class="cost-item labor">
            <div class="cost-header">
              <div class="cost-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="2"/>
                  <path d="M6 20C6 16.6863 8.68629 14 12 14C15.3137 14 18 16.6863 18 20" stroke="currentColor" stroke-width="2"/>
                </svg>
              </div>
              <div class="cost-info">
                <div class="cost-name">{{ t('detailModals.cost.labor') }}</div>
                <div class="cost-amount">{{ formatMoney(costData.labor, 2) }}</div>
              </div>
            </div>
            <div class="cost-percentage">{{ t('detailModals.cost.ofTotal', { percent: getLaborPercentage() }) }}</div>
          </div>

          <div class="cost-item overhead">
            <div class="cost-header">
              <div class="cost-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <path d="M3 12L5 10M5 10L12 3L19 10M5 10V20C5 20.5523 5.44772 21 6 21H9M19 10L21 12M19 10V20C19 20.5523 18.5523 21 18 21H15M9 21C9 21 9 18 9 16C9 14 10 14 12 14C14 14 15 14 15 16C15 18 15 21 15 21M9 21H15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="cost-info">
                <div class="cost-name">{{ t('detailModals.cost.overhead') }}</div>
                <div class="cost-amount">{{ formatMoney(costData.overhead, 2) }}</div>
              </div>
            </div>
            <div class="cost-percentage">{{ t('detailModals.cost.ofTotal', { percent: getOverheadPercentage() }) }}</div>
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

const { t, currentCurrency } = useI18n()

// Month names arrive as English strings ("January" / "Jan"); map to the months.* locale keys
const translateMonth = (name) => {
  if (!name) return ''
  const key = String(name).slice(0, 3).toLowerCase()
  const translated = t(`months.${key}`)
  return translated === `months.${key}` ? name : translated
}

const formatMoney = (amount, decimals = 2) =>
  formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, decimals)

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  costData: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const totalCosts = computed(() => {
  if (!props.costData) return 0
  return props.costData.procurement + props.costData.operational +
         props.costData.labor + props.costData.overhead
})

const getProcurementPercentage = () => {
  if (!props.costData || totalCosts.value === 0) return 0
  return ((props.costData.procurement / totalCosts.value) * 100).toFixed(1)
}

const getOperationalPercentage = () => {
  if (!props.costData || totalCosts.value === 0) return 0
  return ((props.costData.operational / totalCosts.value) * 100).toFixed(1)
}

const getLaborPercentage = () => {
  if (!props.costData || totalCosts.value === 0) return 0
  return ((props.costData.labor / totalCosts.value) * 100).toFixed(1)
}

const getOverheadPercentage = () => {
  if (!props.costData || totalCosts.value === 0) return 0
  return ((props.costData.overhead / totalCosts.value) * 100).toFixed(1)
}

const close = () => {
  emit('close')
}
</script>

<style scoped>
.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8);
}

.cost-summary {
  margin-bottom: var(--space-8);
}

.summary-card {
  padding: var(--space-6);
  border-radius: var(--radius-lg);
  text-align: center;
}

.summary-card.total {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary) 100%);
  color: var(--color-surface);
}

.summary-label {
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  opacity: 0.9;
  margin-bottom: var(--space-2);
}

.summary-value {
  font-size: var(--text-2xl);
  font-weight: 700;
}

.cost-breakdown {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.cost-item {
  padding: var(--space-5);
  border-radius: var(--radius-lg);
  border: 2px solid;
}

.cost-item.procurement {
  border-color: #93c5fd;
  background: var(--color-primary-soft);
}

.cost-item.operational {
  border-color: #c4b5fd;
  background: #f5f3ff;
}

.cost-item.labor {
  border-color: #86efac;
  background: #f0fdf4;
}

.cost-item.overhead {
  border-color: #fcd34d;
  background: #fffbeb;
}

.cost-header {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-2);
}

.cost-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.cost-item.procurement .cost-icon {
  background: var(--color-primary);
  color: var(--color-surface);
}

.cost-item.operational .cost-icon {
  background: #8b5cf6;
  color: var(--color-surface);
}

.cost-item.labor .cost-icon {
  background: #10b981;
  color: var(--color-surface);
}

.cost-item.overhead .cost-icon {
  background: #f59e0b;
  color: var(--color-surface);
}

.cost-info {
  flex: 1;
}

.cost-name {
  font-weight: 600;
  color: var(--color-text);
  font-size: var(--text-base);
  margin-bottom: var(--space-1);
}

.cost-amount {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
}

.cost-percentage {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  font-weight: 500;
}

.modal-footer {
  padding: var(--space-6);
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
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
