<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { api } from '../api'
import LoadError from '../components/LoadError.vue'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const { t, currentLocale, currentCurrency, translateProductName } = useI18n()

const DEBOUNCE_MS = 200
const SLIDER_STEP = 10

const budget = ref(0)
const sliderMax = ref(0)
const result = ref(null)
const loading = ref(true)
const error = ref(null)
const submitting = ref(false)
const submitError = ref(null)
const confirmation = ref(null)

let debounceTimer = null
let requestId = 0
let initialized = false

const items = computed(() => result.value?.items ?? [])
const fullyFundedCount = computed(() => items.value.filter(i => i.fully_funded).length)
const canSubmit = computed(() => items.value.length > 0 && !submitting.value && !loading.value)

const money = (amount, decimals = 2) =>
  formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, decimals)

const formatDate = (value) => {
  const date = new Date(value)
  if (isNaN(date.getTime())) return '-'
  return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
    year: 'numeric', month: 'short', day: 'numeric'
  })
}

const fetchRecommendations = async (options = {}) => {
  const id = ++requestId
  try {
    const data = await api.getRestockRecommendations(budget.value, options)
    if (id !== requestId) return // stale response
    result.value = data
    error.value = null
  } catch (err) {
    if (id !== requestId) return
    error.value = t('restocking.loadError')
    console.error('Restocking load error:', err)
  } finally {
    if (id === requestId) loading.value = false
  }
}

const init = async (options = {}) => {
  try {
    const base = await api.getRestockRecommendations(0, options)
    const full = Number(base.full_restock_cost) || 0
    sliderMax.value = Math.max(100, Math.ceil(full / 100) * 100)
    budget.value = Math.round(full / 2 / SLIDER_STEP) * SLIDER_STEP
  } catch (err) {
    error.value = t('restocking.loadError')
    console.error('Restocking init error:', err)
    loading.value = false
    return
  }
  initialized = true
  await fetchRecommendations(options)
}

const retry = () => {
  error.value = null
  loading.value = true
  return initialized ? fetchRecommendations({ fresh: true }) : init({ fresh: true })
}

watch(budget, () => {
  if (!initialized) return
  confirmation.value = null
  submitError.value = null
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchRecommendations, DEBOUNCE_MS)
})

const placeOrder = async () => {
  if (!canSubmit.value) return
  submitting.value = true
  submitError.value = null
  confirmation.value = null
  // Submit exactly the displayed plan: cancel any pending/in-flight refresh and
  // use the budget the plan was computed for (the slider may have moved since).
  clearTimeout(debounceTimer)
  requestId++
  try {
    confirmation.value = await api.createRestockOrder({
      budget: result.value.budget,
      items: items.value.map(i => ({ item_sku: i.item_sku, quantity: i.recommended_quantity }))
    })
  } catch (err) {
    const detail = err.response?.data?.detail
    submitError.value = typeof detail === 'string' ? detail : t('restocking.submitError')
    console.error('Restock order error:', err)
  } finally {
    submitting.value = false
  }
}

onMounted(init)
onBeforeUnmount(() => {
  clearTimeout(debounceTimer)
  requestId++
})
</script>

<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading && !result" class="loading">{{ t('common.loading') }}</div>
    <LoadError v-else-if="error && !result" @retry="retry" />
    <div v-else>
      <div class="card budget-card">
        <div class="budget-row">
          <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
          <span class="budget-value">{{ money(budget, 0) }}</span>
        </div>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          min="0"
          :max="sliderMax"
          :step="SLIDER_STEP"
          class="budget-slider"
          :aria-label="t('restocking.budgetSlider')"
        />
        <div class="slider-scale">
          <span>{{ money(0, 0) }}</span>
          <span>{{ money(sliderMax, 0) }}</span>
        </div>
      </div>

      <LoadError v-if="error" @retry="retry" />

      <div v-if="result" class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ money(result.budget) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.recommendedTotal') }}</div>
          <div class="stat-value">{{ money(result.total_cost) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
          <div class="stat-value">{{ money(result.remaining_budget) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.itemsRecommended') }}</div>
          <div class="stat-value">{{ items.length }}</div>
          <div class="stat-sub">{{ t('restocking.fullyFunded', { count: fullyFundedCount }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header header-with-action">
          <h3 class="card-title">{{ t('restocking.recommendations') }} ({{ items.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="!canSubmit"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placingOrder') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="submitError" class="notice notice-error" role="alert">{{ submitError }}</div>
        <div v-if="confirmation" class="notice notice-success" role="status">
          <div>
            <strong>{{ t('restocking.confirmation.title') }}</strong>
            <p>
              {{ t('restocking.confirmation.message', {
                orderNumber: confirmation.order_number,
                date: formatDate(confirmation.expected_delivery)
              }) }}
            </p>
          </div>
          <div class="notice-actions">
            <router-link to="/orders" class="link-btn">{{ t('restocking.confirmation.viewInOrders') }}</router-link>
            <button type="button" class="link-btn plain" @click="confirmation = null">
              {{ t('restocking.confirmation.dismiss') }}
            </button>
          </div>
        </div>

        <div v-if="items.length === 0" class="empty-state">
          <strong>{{ t('restocking.emptyTitle') }}</strong>
          <p>{{ t('restocking.emptyDescription') }}</p>
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.demandGap') }}</th>
                <th class="num">{{ t('restocking.table.recommendedQty') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
                <th>{{ t('restocking.table.funding') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.item_sku">
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ translateProductName(item.item_name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td class="num">{{ item.demand_gap.toLocaleString() }}</td>
                <td class="num"><strong>{{ item.recommended_quantity.toLocaleString() }}</strong></td>
                <td class="num">{{ money(item.unit_cost) }}</td>
                <td class="num"><strong>{{ money(item.line_total) }}</strong></td>
                <td class="num">{{ t('restocking.days', { count: item.lead_time_days }) }}</td>
                <td>
                  <span :class="['badge', item.fully_funded ? 'success' : 'warning']">
                    {{ item.fully_funded ? t('restocking.funded.full') : t('restocking.funded.partial') }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.budget-card {
  padding: var(--space-5) var(--space-6);
  margin-bottom: var(--space-6);
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: var(--space-3);
}

.budget-label {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-muted);
}

.budget-value {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
}

.budget-slider {
  width: 100%;
  accent-color: var(--color-text);
  cursor: pointer;
}

.slider-scale {
  display: flex;
  justify-content: space-between;
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  margin-top: var(--space-1);
}

.stat-sub {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  margin-top: var(--space-1);
}

.header-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.place-order-btn {
  background: var(--color-primary);
  color: var(--color-on-primary);
  border: none;
  border-radius: var(--radius-sm);
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-primary-hover);
}

.place-order-btn:disabled {
  background: var(--color-border-strong);
  cursor: not-allowed;
}

.num {
  text-align: right;
}

.notice {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin: 0 var(--space-6) var(--space-4);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  border: 1px solid;
  font-size: var(--text-sm);
}

.notice p {
  margin: var(--space-1) 0 0;
}

.notice-success {
  background: #f0fdf4;
  border-color: #bbf7d0;
  color: #166534;
}

.notice-error {
  background: #fef2f2;
  border-color: #fecaca;
  color: #991b1b;
}

.notice-actions {
  display: flex;
  gap: var(--space-3);
  white-space: nowrap;
}

.link-btn {
  color: var(--color-primary-hover);
  font-weight: 600;
  text-decoration: none;
  background: none;
  border: none;
  padding: 0;
  font-size: var(--text-sm);
  cursor: pointer;
}

.link-btn:hover {
  text-decoration: underline;
}

.link-btn.plain {
  color: var(--color-text-muted);
}

.empty-state {
  padding: var(--space-8);
  text-align: center;
  color: var(--color-text-muted);
}

.empty-state strong {
  color: var(--color-text);
}
</style>
