<template>
  <div class="backlog">
    <div class="page-header">
      <h2>{{ t('views.backlog.title') }}</h2>
      <p>{{ t('views.backlog.description') }}</p>
    </div>

    <AsyncContent :loading="loading" :error="error" @retry="loadBacklog({ fresh: true })">
      <div class="stats-grid">
        <div class="stat-card danger">
          <div class="stat-label">{{ t('views.backlog.highPriority') }}</div>
          <div class="stat-value">{{ priorityCounts.high }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('views.backlog.mediumPriority') }}</div>
          <div class="stat-value">{{ priorityCounts.medium }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('views.backlog.lowPriority') }}</div>
          <div class="stat-value">{{ priorityCounts.low }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('views.backlog.totalItems') }}</div>
          <div class="stat-value">{{ backlogItems.length }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('views.backlog.items') }} ({{ backlogItems.length }})</h3>
          <span v-if="hasActiveFilters" class="filters-note">{{ t('views.backlog.filtersNote') }}</span>
        </div>
        <div v-if="backlogItems.length === 0" class="empty-state">
          <p class="empty-state-text">{{ t('views.backlog.empty') }}</p>
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('views.backlog.orderId') }}</th>
                <th>{{ t('views.backlog.sku') }}</th>
                <th>{{ t('views.backlog.itemName') }}</th>
                <th>{{ t('views.backlog.quantityNeeded') }}</th>
                <th>{{ t('views.backlog.quantityAvailable') }}</th>
                <th>{{ t('views.backlog.shortage') }}</th>
                <th>{{ t('views.backlog.daysDelayed') }}</th>
                <th>{{ t('views.backlog.priority') }}</th>
                <th>{{ t('views.dashboard.actions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in backlogItems"
                :key="item.id"
                class="backlog-row"
                @click="showBacklogDetail(item)"
              >
                <td>
                  <button
                    type="button"
                    class="row-link"
                    :aria-label="`${t('common.viewDetails')}: ${item.order_id} ${item.item_sku}`"
                    @click.stop="showBacklogDetail(item)"
                  >
                    <strong>{{ item.order_id }}</strong>
                  </button>
                </td>
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ translateProductName(item.item_name) }}</td>
                <td>{{ item.quantity_needed }}</td>
                <td>{{ item.quantity_available }}</td>
                <td>
                  <span class="badge danger">
                    {{ Math.abs(item.quantity_needed - item.quantity_available) }} {{ t('views.backlog.unitsShort') }}
                  </span>
                </td>
                <td>
                  <span :class="['days-delayed', { critical: item.days_delayed > 7 }]">
                    {{ item.days_delayed }} {{ t('views.backlog.days') }}
                  </span>
                  <span v-if="item.days_delayed > 7" class="badge danger critical-badge">{{ t('views.backlog.critical') }}</span>
                </td>
                <td>
                  <span :class="['badge', item.priority]">
                    {{ t('priority.' + item.priority) }}
                  </span>
                </td>
                <td>
                  <button
                    v-if="!item.purchase_order_id"
                    type="button"
                    class="po-button create"
                    @click.stop="openPOModal(item)"
                  >
                    {{ t('purchaseOrder.createPO') }}
                  </button>
                  <button
                    v-else
                    type="button"
                    class="po-button view"
                    @click.stop="viewPO(item)"
                  >
                    {{ t('purchaseOrder.viewPO') }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </AsyncContent>

    <BacklogDetailModal
      :is-open="showBacklogModal"
      :backlog-item="selectedBacklogItem"
      @close="showBacklogModal = false"
    />

    <PurchaseOrderModal
      :is-open="showPOModal"
      :backlog-item="selectedBacklogForPO"
      :mode="poModalMode"
      @close="showPOModal = false"
      @po-created="handlePOCreated"
    />
  </div>
</template>

<script>
import { ref, shallowRef, triggerRef, onMounted, computed } from 'vue'
import { api } from '../api'
import AsyncContent from '../components/AsyncContent.vue'
import BacklogDetailModal from '../components/BacklogDetailModal.vue'
import PurchaseOrderModal from '../components/PurchaseOrderModal.vue'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

const PRIORITY_ORDER = { high: 0, medium: 1, low: 2 }

export default {
  name: 'Backlog',
  components: { AsyncContent, BacklogDetailModal, PurchaseOrderModal },
  setup() {
    const { t, translateProductName } = useI18n()
    const { hasActiveFilters } = useFilters()
    const loading = ref(true)
    const error = ref(null)
    const allBacklogItems = shallowRef([])

    const showBacklogModal = ref(false)
    const selectedBacklogItem = ref(null)
    const showPOModal = ref(false)
    const selectedBacklogForPO = ref(null)
    const poModalMode = ref('create')

    // Backlog items have no warehouse or category and /api/backlog is unfiltered,
    // so the global filters never apply here. Sorted by priority, then days delayed.
    const backlogItems = computed(() =>
      [...allBacklogItems.value].sort((a, b) =>
        (PRIORITY_ORDER[a.priority] ?? 3) - (PRIORITY_ORDER[b.priority] ?? 3) ||
        (b.days_delayed || 0) - (a.days_delayed || 0)
      )
    )

    const priorityCounts = computed(() => {
      const counts = { high: 0, medium: 0, low: 0 }
      for (const item of allBacklogItems.value) {
        if (item.priority in counts) counts[item.priority]++
      }
      return counts
    })

    let latestRequestId = 0

    const loadBacklog = async (options = {}) => {
      const requestId = ++latestRequestId
      try {
        loading.value = true
        error.value = null
        const data = await api.getBacklog(options)

        if (requestId !== latestRequestId) return // stale response

        allBacklogItems.value = data
      } catch (err) {
        if (requestId !== latestRequestId) return
        console.error('Load error:', err)
        error.value = t('errors.loadFailed')
      } finally {
        if (requestId === latestRequestId) loading.value = false
      }
    }

    const showBacklogDetail = (item) => {
      selectedBacklogItem.value = item
      showBacklogModal.value = true
    }

    const openPOModal = (item) => {
      selectedBacklogForPO.value = item
      poModalMode.value = 'create'
      showPOModal.value = true
    }

    const viewPO = (item) => {
      selectedBacklogForPO.value = item
      poModalMode.value = 'view'
      showPOModal.value = true
    }

    const handlePOCreated = (poData) => {
      // Update the backlog item with the new PO ID
      const item = allBacklogItems.value.find(b => b.id === poData.backlog_item_id)
      if (item) {
        item.purchase_order_id = poData.id
        item.purchase_order = poData
        triggerRef(allBacklogItems)
      }
      showPOModal.value = false
    }

    onMounted(loadBacklog)

    return {
      t,
      translateProductName,
      hasActiveFilters,
      loading,
      loadBacklog,
      error,
      backlogItems,
      priorityCounts,
      showBacklogModal,
      selectedBacklogItem,
      showPOModal,
      selectedBacklogForPO,
      poModalMode,
      showBacklogDetail,
      openPOModal,
      viewPO,
      handlePOCreated
    }
  }
}
</script>

<style scoped>
.filters-note {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

.empty-state {
  padding: var(--space-12);
  text-align: center;
}

.empty-state-text {
  margin: 0;
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--color-success);
}

.backlog-row { cursor: pointer; }

.row-link {
  background: none;
  border: none;
  padding: 0;
  font: inherit;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.row-link:focus-visible,
.po-button:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.days-delayed { color: var(--color-warning); font-weight: 600; }
.days-delayed.critical { color: var(--color-danger); }
.critical-badge { margin-left: var(--space-2); }

.po-button {
  padding: var(--space-2) var(--space-4);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
  white-space: nowrap;
}

.po-button.create {
  background: var(--color-primary);
  color: var(--color-surface);
}

.po-button.view {
  background: var(--color-text-muted);
  color: var(--color-surface);
}

.po-button:hover { transform: translateY(-1px); }
</style>
