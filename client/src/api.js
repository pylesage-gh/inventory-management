import axios from 'axios'

const API_BASE_URL = 'http://localhost:8001/api'

// ---- GET cache: keyed by full URL, short TTL, in-flight de-duplication ----
const CACHE_TTL_MS = 30000
const cache = new Map() // url -> { time, data }
const inflight = new Map() // url -> Promise
let cacheGeneration = 0

export function clearCache() {
  cacheGeneration++
  cache.clear()
  inflight.clear()
}

// options.fresh bypasses (and refreshes) the cache, e.g. for a Retry button
async function cachedGet(url, options = {}) {
  if (!options.fresh) {
    const hit = cache.get(url)
    if (hit && Date.now() - hit.time < CACHE_TTL_MS) return hit.data
    const pending = inflight.get(url)
    if (pending) return pending
  }
  const generation = cacheGeneration
  const request = axios.get(url).then(response => {
    // Don't store results that raced with a write (cache was cleared meanwhile)
    if (generation === cacheGeneration) cache.set(url, { time: Date.now(), data: response.data })
    return response.data
  }).finally(() => {
    if (inflight.get(url) === request) inflight.delete(url)
  })
  inflight.set(url, request)
  return request
}

// Any write invalidates every cached read
async function write(method, url, body) {
  try {
    const response = await axios({ method, url, data: body })
    return response.data
  } finally {
    clearCache()
  }
}

export const api = {
  async getInventory(filters = {}, options = {}) {
    const params = new URLSearchParams()
    if (filters.warehouse && filters.warehouse !== 'all') params.append('warehouse', filters.warehouse)
    if (filters.category && filters.category !== 'all') params.append('category', filters.category)

    return cachedGet(`${API_BASE_URL}/inventory?${params.toString()}`, options)
  },

  async getInventoryItem(id, options = {}) {
    return cachedGet(`${API_BASE_URL}/inventory/${id}`, options)
  },

  async getOrders(filters = {}, options = {}) {
    const params = new URLSearchParams()
    if (filters.warehouse && filters.warehouse !== 'all') params.append('warehouse', filters.warehouse)
    if (filters.category && filters.category !== 'all') params.append('category', filters.category)
    if (filters.status && filters.status !== 'all') params.append('status', filters.status)
    if (filters.month && filters.month !== 'all') params.append('month', filters.month)

    return cachedGet(`${API_BASE_URL}/orders?${params.toString()}`, options)
  },

  async getOrder(id, options = {}) {
    return cachedGet(`${API_BASE_URL}/orders/${id}`, options)
  },

  async getDemandForecasts(options = {}) {
    return cachedGet(`${API_BASE_URL}/demand`, options)
  },

  async getBacklog(options = {}) {
    return cachedGet(`${API_BASE_URL}/backlog`, options)
  },

  async getDashboardSummary(filters = {}, options = {}) {
    const params = new URLSearchParams()
    if (filters.warehouse && filters.warehouse !== 'all') params.append('warehouse', filters.warehouse)
    if (filters.category && filters.category !== 'all') params.append('category', filters.category)
    if (filters.status && filters.status !== 'all') params.append('status', filters.status)
    if (filters.month && filters.month !== 'all') params.append('month', filters.month)

    return cachedGet(`${API_BASE_URL}/dashboard/summary?${params.toString()}`, options)
  },

  async getSpendingSummary(options = {}) {
    return cachedGet(`${API_BASE_URL}/spending/summary`, options)
  },

  async getMonthlySpending(options = {}) {
    return cachedGet(`${API_BASE_URL}/spending/monthly`, options)
  },

  async getCategorySpending(options = {}) {
    return cachedGet(`${API_BASE_URL}/spending/categories`, options)
  },

  async getTransactions(options = {}) {
    return cachedGet(`${API_BASE_URL}/spending/transactions`, options)
  },

  async getTasks(options = {}) {
    return cachedGet(`${API_BASE_URL}/tasks`, options)
  },

  async createTask(taskData) {
    return write('post', `${API_BASE_URL}/tasks`, taskData)
  },

  async deleteTask(taskId) {
    return write('delete', `${API_BASE_URL}/tasks/${taskId}`)
  },

  async toggleTask(taskId) {
    return write('patch', `${API_BASE_URL}/tasks/${taskId}`)
  },

  async getPurchaseOrder(poId, options = {}) {
    return cachedGet(`${API_BASE_URL}/purchase-orders/${poId}`, options)
  },

  async createPurchaseOrder(purchaseOrderData) {
    return write('post', `${API_BASE_URL}/purchase-orders`, purchaseOrderData)
  },

  async getPurchaseOrderByBacklogItem(backlogItemId, options = {}) {
    return cachedGet(`${API_BASE_URL}/purchase-orders/${backlogItemId}`, options)
  },

  async getRestockRecommendations(budget, options = {}) {
    return cachedGet(`${API_BASE_URL}/restocking/recommendations?budget=${encodeURIComponent(budget)}`, options)
  },

  async createRestockOrder(payload) {
    return write('post', `${API_BASE_URL}/restocking/orders`, payload)
  },

  async getQuarterlyReports(filters = {}, options = {}) {
    const params = new URLSearchParams()
    if (filters.warehouse && filters.warehouse !== 'all') params.append('warehouse', filters.warehouse)
    if (filters.category && filters.category !== 'all') params.append('category', filters.category)
    if (filters.status && filters.status !== 'all') params.append('status', filters.status)
    if (filters.month && filters.month !== 'all') params.append('month', filters.month)

    return cachedGet(`${API_BASE_URL}/reports/quarterly?${params.toString()}`, options)
  },

  async getMonthlyTrends(filters = {}, options = {}) {
    const params = new URLSearchParams()
    if (filters.warehouse && filters.warehouse !== 'all') params.append('warehouse', filters.warehouse)
    if (filters.category && filters.category !== 'all') params.append('category', filters.category)
    if (filters.status && filters.status !== 'all') params.append('status', filters.status)
    if (filters.month && filters.month !== 'all') params.append('month', filters.month)

    return cachedGet(`${API_BASE_URL}/reports/monthly-trends?${params.toString()}`, options)
  },

  async getRestockOrders(options = {}) {
    return cachedGet(`${API_BASE_URL}/restocking/orders`, options)
  }
}
