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
          <div class="stat-value">{{ getBacklogByPriority('high').length }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('views.backlog.mediumPriority') }}</div>
          <div class="stat-value">{{ getBacklogByPriority('medium').length }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('views.backlog.lowPriority') }}</div>
          <div class="stat-value">{{ getBacklogByPriority('low').length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('views.backlog.totalItems') }}</div>
          <div class="stat-value">{{ backlogItems.length }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('views.backlog.items') }}</h3>
        </div>
        <div v-if="backlogItems.length === 0" style="padding: 3rem; text-align: center;">
          <p style="font-size: 1.125rem; color: #10b981; font-weight: 600;">
            {{ t('views.backlog.empty') }}
          </p>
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
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in backlogItems" :key="item.id">
                <td><strong>{{ item.order_id }}</strong></td>
                <td><strong>{{ item.item_sku }}</strong></td>
                <td>{{ item.item_name }}</td>
                <td>{{ item.quantity_needed }}</td>
                <td>{{ item.quantity_available }}</td>
                <td>
                  <span class="badge danger">
                    {{ item.quantity_needed - item.quantity_available }} {{ t('views.backlog.unitsShort') }}
                  </span>
                </td>
                <td>
                  <span :style="{ color: item.days_delayed > 7 ? '#ef4444' : '#f59e0b' }">
                    {{ item.days_delayed }} {{ t('views.backlog.days') }}
                  </span>
                </td>
                <td>
                  <span :class="['badge', item.priority]">
                    {{ t('priority.' + item.priority) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </AsyncContent>
  </div>
</template>

<script>
import { ref, onMounted, watch, computed } from 'vue'
import { api } from '../api'
import AsyncContent from '../components/AsyncContent.vue'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'Backlog',
  components: { AsyncContent },
  setup() {
    const { t } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const allBacklogItems = ref([])
    const inventoryItems = ref([])

    // Use shared filters
    const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters()

    // Filter backlog based on inventory filters
    const backlogItems = computed(() => {
      if (selectedLocation.value === 'all' && selectedCategory.value === 'all') {
        return allBacklogItems.value
      }

      // Get SKUs of items that match the filters
      const validSkus = new Set(inventoryItems.value.map(item => item.sku))
      return allBacklogItems.value.filter(b => validSkus.has(b.item_sku))
    })

    let latestRequestId = 0

    const loadBacklog = async (options = {}) => {
      const requestId = ++latestRequestId
      try {
        loading.value = true
        error.value = null
        const filters = getCurrentFilters()

        const [backlogData, inventoryData] = await Promise.all([
          api.getBacklog(options),
          api.getInventory({
            warehouse: filters.warehouse,
            category: filters.category
          }, options)
        ])

        if (requestId !== latestRequestId) return // stale response

        allBacklogItems.value = backlogData
        inventoryItems.value = inventoryData
      } catch (err) {
        if (requestId !== latestRequestId) return
        console.error('Load error:', err)
        error.value = t('errors.loadFailed')
      } finally {
        if (requestId === latestRequestId) loading.value = false
      }
    }

    const getBacklogByPriority = (priority) => {
      return backlogItems.value.filter(item => item.priority === priority)
    }

    // Watch for filter changes and reload data
    watch([selectedLocation, selectedCategory], () => {
      loadBacklog()
    })

    onMounted(loadBacklog)

    return {
      t,
      loading,
      loadBacklog,
      error,
      backlogItems,
      getBacklogByPriority
    }
  }
}
</script>
