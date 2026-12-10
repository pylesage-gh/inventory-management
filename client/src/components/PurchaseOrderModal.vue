<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div class="modal-container" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">
              {{ mode === 'view' ? t('purchaseOrder.viewTitle') : t('purchaseOrder.createTitle') }}
            </h3>
            <button class="close-button" @click="close" :aria-label="t('purchaseOrder.close')">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="item-context">
              <div class="item-name">{{ translateProductName(backlogItem.item_name) }}</div>
              <div class="item-meta">
                <span>{{ t('purchaseOrder.sku') }}: <span class="mono">{{ backlogItem.item_sku }}</span></span>
                <span>{{ t('purchaseOrder.shortage') }}: <strong class="danger-text">{{ shortage }} {{ t('purchaseOrder.units') }}</strong></span>
              </div>
            </div>

            <!-- View mode -->
            <template v-if="mode === 'view'">
              <div v-if="loadingPO" class="state-message">{{ t('purchaseOrder.loading') }}</div>
              <div v-else-if="loadError" class="error-message">{{ loadError }}</div>
              <div v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.poNumber') }}</div>
                  <div class="info-value mono">{{ purchaseOrder.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.status') }}</div>
                  <div class="info-value"><span class="badge">{{ purchaseOrder.status }}</span></div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.supplier') }}</div>
                  <div class="info-value">{{ purchaseOrder.supplier_name }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.quantity') }}</div>
                  <div class="info-value">{{ purchaseOrder.quantity }} {{ t('purchaseOrder.units') }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.unitCost') }}</div>
                  <div class="info-value">{{ formatCurrencyWithDecimals(purchaseOrder.unit_cost, currentCurrency, 2) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.total') }}</div>
                  <div class="info-value total">{{ formatCurrencyWithDecimals(poTotal, currentCurrency, 2) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.expectedDelivery') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.expected_delivery_date) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.createdDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.created_date) }}</div>
                </div>
                <div class="info-item full-width">
                  <div class="info-label">{{ t('purchaseOrder.notes') }}</div>
                  <div class="info-value">{{ purchaseOrder.notes || t('purchaseOrder.noNotes') }}</div>
                </div>
              </div>
            </template>

            <!-- Create mode -->
            <form v-else id="po-form" class="po-form" novalidate @submit.prevent="submit">
              <div class="form-group">
                <label class="form-label" for="po-supplier">{{ t('purchaseOrder.supplier') }}</label>
                <input id="po-supplier" v-model="form.supplier_name" class="form-input" type="text"
                  :class="{ invalid: errors.supplier_name }" :placeholder="t('purchaseOrder.supplierPlaceholder')" />
                <span v-if="errors.supplier_name" class="field-error">{{ errors.supplier_name }}</span>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label class="form-label" for="po-quantity">{{ t('purchaseOrder.quantity') }}</label>
                  <input id="po-quantity" v-model.number="form.quantity" class="form-input" type="number" min="1" step="1"
                    :class="{ invalid: errors.quantity }" />
                  <span v-if="errors.quantity" class="field-error">{{ errors.quantity }}</span>
                </div>
                <div class="form-group">
                  <label class="form-label" for="po-cost">{{ t('purchaseOrder.unitCost') }}</label>
                  <input id="po-cost" v-model.number="form.unit_cost" class="form-input" type="number" min="0" step="0.01"
                    :class="{ invalid: errors.unit_cost }" />
                  <span v-if="errors.unit_cost" class="field-error">{{ errors.unit_cost }}</span>
                </div>
              </div>

              <div class="form-group">
                <label class="form-label" for="po-date">{{ t('purchaseOrder.expectedDelivery') }}</label>
                <input id="po-date" v-model="form.expected_delivery_date" class="form-input" type="date" :min="today"
                  :class="{ invalid: errors.expected_delivery_date }" />
                <span v-if="errors.expected_delivery_date" class="field-error">{{ errors.expected_delivery_date }}</span>
              </div>

              <div class="form-group">
                <label class="form-label" for="po-notes">{{ t('purchaseOrder.notes') }} <span class="optional">({{ t('purchaseOrder.optional') }})</span></label>
                <textarea id="po-notes" v-model="form.notes" class="form-input" rows="3"></textarea>
              </div>

              <div v-if="submitError" class="error-message">{{ submitError }}</div>
            </form>
          </div>

          <div class="modal-footer">
            <button class="btn-secondary" type="button" @click="close">{{ t('purchaseOrder.close') }}</button>
            <button v-if="mode !== 'view'" class="btn-primary" type="submit" form="po-form" :disabled="submitting">
              {{ submitting ? t('purchaseOrder.submitting') : t('purchaseOrder.submit') }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { ref, reactive, computed, watch } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const getToday = () => {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export default {
  name: 'PurchaseOrderModal',
  props: {
    isOpen: { type: Boolean, default: false },
    backlogItem: { type: Object, default: null },
    mode: { type: String, default: 'create', validator: (v) => ['create', 'view'].includes(v) }
  },
  emits: ['close', 'po-created'],
  setup(props, { emit }) {
    const { t, currentCurrency, translateProductName, currentLocale } = useI18n()

    const today = ref(getToday())
    const form = reactive({ supplier_name: '', quantity: 1, unit_cost: null, expected_delivery_date: '', notes: '' })
    const errors = reactive({})
    const submitting = ref(false)
    const submitError = ref(null)

    const purchaseOrder = ref(null)
    const loadingPO = ref(false)
    const loadError = ref(null)

    const shortage = computed(() => {
      if (!props.backlogItem) return 0
      return Math.max(props.backlogItem.quantity_needed - props.backlogItem.quantity_available, 0)
    })

    const poTotal = computed(() => {
      if (!purchaseOrder.value) return 0
      return purchaseOrder.value.quantity * purchaseOrder.value.unit_cost
    })

    const resetForm = () => {
      today.value = getToday()
      form.supplier_name = ''
      form.quantity = shortage.value || 1
      form.unit_cost = null
      form.expected_delivery_date = ''
      form.notes = ''
      Object.keys(errors).forEach((k) => delete errors[k])
      submitError.value = null
      submitting.value = false
    }

    const loadPO = async () => {
      purchaseOrder.value = null
      loadError.value = null
      const poId = props.backlogItem && props.backlogItem.purchase_order_id
      if (!poId) {
        loadError.value = t('purchaseOrder.loadFailed')
        return
      }
      loadingPO.value = true
      try {
        purchaseOrder.value = await api.getPurchaseOrder(poId)
      } catch (err) {
        loadError.value = (err.response && err.response.data && err.response.data.detail) || t('purchaseOrder.loadFailed')
        console.error('Failed to load purchase order:', err)
      } finally {
        loadingPO.value = false
      }
    }

    watch(
      () => [props.isOpen, props.mode, props.backlogItem],
      () => {
        if (!props.isOpen || !props.backlogItem) return
        if (props.mode === 'view') loadPO()
        else resetForm()
      },
      { immediate: true }
    )

    const validate = () => {
      Object.keys(errors).forEach((k) => delete errors[k])
      if (!form.supplier_name.trim()) errors.supplier_name = t('purchaseOrder.errors.supplierRequired')
      if (!Number.isInteger(form.quantity) || form.quantity <= 0) errors.quantity = t('purchaseOrder.errors.quantityInvalid')
      if (typeof form.unit_cost !== 'number' || isNaN(form.unit_cost) || form.unit_cost < 0) errors.unit_cost = t('purchaseOrder.errors.unitCostInvalid')
      if (!form.expected_delivery_date) errors.expected_delivery_date = t('purchaseOrder.errors.dateRequired')
      else if (form.expected_delivery_date < today.value) errors.expected_delivery_date = t('purchaseOrder.errors.datePast')
      return Object.keys(errors).length === 0
    }

    const submit = async () => {
      if (submitting.value) return
      submitError.value = null
      if (!validate()) return
      submitting.value = true
      try {
        const payload = {
          backlog_item_id: props.backlogItem.id,
          supplier_name: form.supplier_name.trim(),
          quantity: form.quantity,
          unit_cost: form.unit_cost,
          expected_delivery_date: form.expected_delivery_date
        }
        if (form.notes.trim()) payload.notes = form.notes.trim()
        const created = await api.createPurchaseOrder(payload)
        emit('po-created', created)
      } catch (err) {
        const detail = err.response && err.response.data && err.response.data.detail
        submitError.value = typeof detail === 'string'
          ? detail
          : Array.isArray(detail) && detail.length
            ? detail.map((d) => d.msg).join('; ')
            : t('purchaseOrder.errors.submitFailed')
        console.error('Failed to create purchase order:', err)
      } finally {
        submitting.value = false
      }
    }

    const close = () => emit('close')

    const formatDate = (dateString) => {
      if (!dateString) return t('purchaseOrder.na')
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
        year: 'numeric', month: 'long', day: 'numeric'
      })
    }

    return {
      t, currentCurrency, translateProductName, formatCurrencyWithDecimals, formatDate,
      today, form, errors, submitting, submitError, submit, close,
      purchaseOrder, loadingPO, loadError, shortage, poTotal
    }
  }
}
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
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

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

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-8);
}

.item-context {
  padding: var(--space-4);
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-6);
}

.item-name {
  font-size: var(--text-lg);
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: var(--space-2);
}

.item-meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-5);
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}

.mono {
  font-family: 'Monaco', 'Courier New', monospace;
}

.danger-text {
  color: #dc2626;
}

.po-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
}

.form-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-label {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-secondary);
}

.optional {
  font-weight: 400;
  color: var(--color-text-muted);
}

.form-input {
  padding: var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-family: inherit;
  color: var(--color-text);
  background: var(--color-surface);
  transition: border-color 0.2s ease;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-text-muted);
}

.form-input.invalid {
  border-color: #dc2626;
}

textarea.form-input {
  resize: vertical;
}

.field-error {
  font-size: var(--text-sm);
  color: #dc2626;
}

.error-message {
  padding: var(--space-3) var(--space-4);
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  color: #991b1b;
  font-size: var(--text-sm);
}

.state-message {
  text-align: center;
  padding: var(--space-8);
  color: var(--color-text-muted);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-6);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.info-item.full-width {
  grid-column: 1 / -1;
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

.info-value.total {
  font-size: var(--text-lg);
  font-weight: 700;
}

.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  background: #dbeafe;
  color: #1e40af;
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: capitalize;
}

.modal-footer {
  padding: var(--space-6);
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
}

.btn-secondary,
.btn-primary {
  padding: 0.625rem var(--space-5);
  border-radius: var(--radius-md);
  font-weight: 500;
  font-size: var(--text-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  font-family: inherit;
}

.btn-secondary {
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  color: var(--color-text-secondary);
}

.btn-secondary:hover {
  background: var(--color-border);
  border-color: var(--color-border-strong);
}

.btn-primary {
  background: #0f172a;
  border: 1px solid #0f172a;
  color: #fff;
}

.btn-primary:hover:not(:disabled) {
  background: #1e293b;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Modal transition animations */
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
