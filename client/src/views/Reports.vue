<template>
  <div class="reports">
    <div class="page-header">
      <h2>{{ t('reports.title') }}</h2>
      <p>{{ t('reports.subtitle') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error" role="alert">{{ error }}</div>
    <div v-else-if="isEmpty" class="card">
      <div class="empty-state">{{ t('reports.empty') }}</div>
    </div>
    <div v-else>
      <!-- Quarterly Performance -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.quarterly.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.quarterly.quarter') }}</th>
                <th>{{ t('reports.quarterly.totalOrders') }}</th>
                <th>{{ t('reports.quarterly.totalRevenue') }}</th>
                <th>{{ t('reports.quarterly.avgOrderValue') }}</th>
                <th>{{ t('reports.quarterly.fulfillmentRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="q in quarterlyData" :key="q.quarter">
                <td><strong>{{ q.quarter }}</strong></td>
                <td>{{ q.total_orders }}</td>
                <td>{{ formatMoney(q.total_revenue) }}</td>
                <td>{{ formatMoney(q.avg_order_value) }}</td>
                <td>
                  <span :class="getFulfillmentClass(q.fulfillment_rate)">
                    {{ q.fulfillment_rate }}%
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Monthly Trends Chart -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.trend.title') }}</h3>
        </div>
        <div class="chart-container">
          <div class="bar-chart" role="img" :aria-label="chartLabel">
            <div v-for="m in monthlyRows" :key="m.month" class="bar-wrapper">
              <div class="bar-container">
                <div
                  class="bar"
                  :style="{ height: m.barHeight + 'px' }"
                  :title="m.label + ': ' + m.revenueText"
                ></div>
              </div>
              <div class="bar-label">{{ m.label }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Month-over-Month Comparison -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.mom.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.mom.month') }}</th>
                <th>{{ t('reports.mom.orders') }}</th>
                <th>{{ t('reports.mom.revenue') }}</th>
                <th>{{ t('reports.mom.change') }}</th>
                <th>{{ t('reports.mom.growthRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in monthlyRows" :key="m.month">
                <td><strong>{{ m.label }}</strong></td>
                <td>{{ m.order_count }}</td>
                <td>{{ m.revenueText }}</td>
                <td>
                  <span v-if="m.changeText !== null" :class="m.changeClass">{{ m.changeText }}</span>
                  <span v-else>-</span>
                </td>
                <td>
                  <span v-if="m.changeText !== null" :class="m.changeClass">{{ m.growthText }}</span>
                  <span v-else>-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Summary Stats -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalRevenue') }}</div>
          <div class="stat-value">{{ formatMoney(totalRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.avgMonthlyRevenue') }}</div>
          <div class="stat-value">{{ formatMoney(avgMonthlyRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalOrders') }}</div>
          <div class="stat-value">{{ totalOrders }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.bestQuarter') }}</div>
          <div class="stat-value">{{ bestQuarter }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const { t, currentLocale, currentCurrency } = useI18n()
const { selectedPeriod, selectedLocation, selectedCategory, selectedStatus, getCurrentFilters } = useFilters()

const MAX_BAR_HEIGHT = 200

const loading = ref(true)
const error = ref(null)
const quarterlyData = ref([])
const monthlyData = ref([])

let latestRequestId = 0

const loadData = async () => {
  const requestId = ++latestRequestId
  loading.value = true
  error.value = null
  try {
    const filters = getCurrentFilters()
    const [quarterly, monthly] = await Promise.all([
      api.getQuarterlyReports(filters),
      api.getMonthlyTrends(filters)
    ])
    if (requestId !== latestRequestId) return // stale response
    quarterlyData.value = Array.isArray(quarterly) ? quarterly : []
    monthlyData.value = Array.isArray(monthly) ? monthly : []
  } catch (err) {
    if (requestId !== latestRequestId) return
    error.value = t('reports.loadError')
    console.error('Reports load error:', err)
  } finally {
    if (requestId === latestRequestId) loading.value = false
  }
}

watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], loadData)
onMounted(loadData)

const intlLocale = computed(() => (currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'))

const formatMoney = (amount) =>
  formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, 2)

const formatMonth = (monthStr) => {
  const match = /^(\d{4})-(0[1-9]|1[0-2])$/.exec(String(monthStr))
  if (!match) return String(monthStr ?? '-')
  const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, 1))
  if (isNaN(date.getTime())) return String(monthStr)
  return new Intl.DateTimeFormat(intlLocale.value, {
    year: 'numeric',
    month: 'short',
    timeZone: 'UTC'
  }).format(date)
}

const getFulfillmentClass = (rate) => {
  if (rate >= 90) return 'badge success'
  if (rate >= 75) return 'badge warning'
  return 'badge danger'
}

const maxRevenue = computed(() =>
  monthlyData.value.reduce((max, m) => Math.max(max, Number(m.revenue) || 0), 0)
)

const monthlyRows = computed(() =>
  monthlyData.value.map((m, i, arr) => {
    const revenue = Number(m.revenue) || 0
    const row = {
      ...m,
      label: formatMonth(m.month),
      revenueText: formatMoney(revenue),
      barHeight: maxRevenue.value > 0 ? (revenue / maxRevenue.value) * MAX_BAR_HEIGHT : 0,
      changeText: null,
      growthText: '-',
      changeClass: ''
    }
    if (i > 0) {
      const prev = Number(arr[i - 1].revenue) || 0
      const change = revenue - prev
      row.changeClass = change > 0 ? 'positive-change' : change < 0 ? 'negative-change' : ''
      row.changeText = (change > 0 ? '+' : change < 0 ? '-' : '') + formatMoney(Math.abs(change))
      if (prev === 0) {
        row.growthText = 'N/A'
      } else {
        const rate = (change / prev) * 100
        row.growthText = (rate > 0 ? '+' : '') + rate.toFixed(1) + '%'
      }
    }
    return row
  })
)

const chartLabel = computed(() =>
  t('reports.trend.chartLabel', {
    summary: monthlyRows.value.map(m => `${m.label} ${m.revenueText}`).join(', ')
  })
)

const isEmpty = computed(() => quarterlyData.value.length === 0 && monthlyData.value.length === 0)

const totalRevenue = computed(() =>
  monthlyData.value.reduce((sum, m) => sum + (Number(m.revenue) || 0), 0)
)
const avgMonthlyRevenue = computed(() =>
  monthlyData.value.length > 0 ? totalRevenue.value / monthlyData.value.length : 0
)
const totalOrders = computed(() =>
  monthlyData.value.reduce((sum, m) => sum + (Number(m.order_count) || 0), 0)
)
const bestQuarter = computed(() => {
  let best = null
  for (const q of quarterlyData.value) {
    if (q.total_revenue > 0 && (!best || q.total_revenue > best.total_revenue)) best = q
  }
  return best ? best.quarter : '-'
})
</script>

<style scoped>

.chart-container {
  padding: var(--space-8) var(--space-4);
  min-height: 300px;
  overflow-x: auto;
}

.bar-chart {
  min-width: 560px;
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 250px;
  gap: var(--space-2);
}

.bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 80px;
}

.bar-container {
  height: 200px;
  display: flex;
  align-items: flex-end;
  width: 100%;
}

.bar {
  width: 100%;
  background: linear-gradient(to top, var(--color-primary), #60a5fa);
  border-radius: 4px 4px 0 0;
  transition: all var(--transition-fast);
  cursor: pointer;
}

.bar:hover {
  background: linear-gradient(to top, var(--color-primary), var(--color-primary));
}

.bar-label {
  margin-top: var(--space-2);
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  text-align: center;
  transform: rotate(-45deg);
  white-space: nowrap;
  margin-top: var(--space-6);
}

.positive-change {
  color: var(--color-success);
  font-weight: 600;
}

.negative-change {
  color: var(--color-danger);
  font-weight: 600;
}


.empty-state {
  padding: var(--space-8) var(--space-4);
  text-align: center;
  color: var(--color-text-muted);
}
</style>
