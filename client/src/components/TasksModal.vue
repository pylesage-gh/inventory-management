<template>
  <BaseModal
    :show="Boolean(isOpen)"
    :title="t('tasks.title')"
    max-width="900px"
    variant="tasks"
    @close="close"
  >
      <div class="modal-body">
        <!-- Add Task Form -->
        <div class="task-form">
          <div class="form-row">
            <div class="form-group flex-1">
              <label for="task-title">{{ t('tasks.taskTitle') }}</label>
              <input
                id="task-title"
                v-model="newTask.title"
                type="text"
                maxlength="200"
                :placeholder="t('tasks.taskTitlePlaceholder')"
                class="task-input"
                @keyup.enter="handleAddTask"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="task-priority">{{ t('tasks.priority') }}</label>
              <select
                id="task-priority"
                v-model="newTask.priority"
                class="task-select"
              >
                <option value="high">{{ t('priority.high') }}</option>
                <option value="medium">{{ t('priority.medium') }}</option>
                <option value="low">{{ t('priority.low') }}</option>
              </select>
            </div>

            <div class="form-group">
              <label for="task-due-date">{{ t('tasks.dueDate') }}</label>
              <input
                id="task-due-date"
                v-model="newTask.dueDate"
                type="date"
                class="task-input"
              />
            </div>

            <div class="form-group-btn">
              <button @click="handleAddTask" class="task-add-btn" :disabled="!newTask.title.trim() || !newTask.dueDate">
                {{ t('tasks.addTask') }}
              </button>
            </div>
          </div>
        </div>

        <div class="tasks-divider"></div>

        <!-- Tasks List -->
        <div v-if="error" class="task-error" role="alert">{{ error }}</div>

        <div v-if="sortedTasks.length === 0" class="no-tasks">
          {{ t('tasks.noTasks') }}
        </div>

        <div v-else class="tasks-list">
          <div
            v-for="task in sortedTasks"
            :key="task.id"
            class="task-item"
            :class="[`priority-${task.priority}`, { completed: task.status === 'completed' }]"
          >
            <div class="task-header">
              <label class="task-check-title">
                <input
                  type="checkbox"
                  :checked="task.status === 'completed'"
                  @change="$emit('toggle-task', task.id)"
                  class="task-checkbox"
                />
                <span class="task-title">{{ task.title }}</span>
              </label>
              <button
                type="button"
                @click="requestDelete(task.id)"
                class="task-delete-btn"
                :title="t('tasks.deleteTask')"
                :aria-label="`${t('tasks.deleteTask')}: ${task.title}`"
              >
                <span aria-hidden="true">×</span>
              </button>
            </div>

            <div class="task-footer">
              <span class="priority-badge" :class="task.priority">
                {{ translatePriority(task.priority) }}
              </span>
              <div class="task-due-date">
                <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                  <rect x="2" y="3" width="10" height="9" rx="1" stroke="currentColor" stroke-width="1.2"/>
                  <path d="M4.5 1.5V4.5M9.5 1.5V4.5M2 6H12" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
                </svg>
                {{ formatDueDate(task.dueDate) }}
              </div>
              <span class="status-badge" :class="getStatusClass(task.dueDate, task.status)">
                {{ getStatusText(task.dueDate, task.status) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div v-if="pending" class="undo-bar" role="status">
        <span>{{ t('tasks.deleted') }}</span>
        <button type="button" class="undo-btn" @click="undoDelete">{{ t('tasks.undo') }}</button>
      </div>

      <div class="modal-footer">
        <button class="btn-secondary" @click="close">{{ t('common.close') }}</button>
      </div>
  </BaseModal>
</template>

<script>
import BaseModal from './BaseModal.vue'
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { formatDate } from '../utils/date'

const UNDO_MS = 5000
const DAY_MS = 24 * 60 * 60 * 1000

// Days from today (local) to a YYYY-MM-DD date; null if not a valid date
const daysUntil = (value) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(value ?? ''))
  if (!m) return null
  const due = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]))
  if (isNaN(due)) return null
  const now = new Date()
  const today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())
  return Math.round((due - today) / DAY_MS)
}

export default {
  name: 'TasksModal',
  components: { BaseModal },
  props: {
    isOpen: {
      type: Boolean,
      required: true
    },
    tasks: {
      type: Array,
      default: () => []
    },
    error: {
      type: String,
      default: ''
    }
  },
  emits: ['close', 'add-task', 'delete-task', 'toggle-task'],
  setup(props, { emit }) {
    const { t } = useI18n()
    const newTask = ref({
      title: '',
      priority: 'medium',
      dueDate: ''
    })
    const lastSubmitted = ref(null)
    const hiddenIds = ref([])
    const pending = ref(null)
    let pendingTimer = null

    const sortedTasks = computed(() =>
      props.tasks.filter(task => !hiddenIds.value.includes(task.id))
    )

    const commitDelete = () => {
      if (!pending.value) return
      clearTimeout(pendingTimer)
      const id = pending.value
      pending.value = null
      emit('delete-task', id)
    }

    const requestDelete = (id) => {
      commitDelete()
      hiddenIds.value.push(id)
      pending.value = id
      pendingTimer = setTimeout(commitDelete, UNDO_MS)
    }

    const undoDelete = () => {
      if (!pending.value) return
      clearTimeout(pendingTimer)
      hiddenIds.value = hiddenIds.value.filter(id => id !== pending.value)
      pending.value = null
    }

    // Drop hidden ids once the parent has removed the task
    watch(() => props.tasks, (list) => {
      hiddenIds.value = hiddenIds.value.filter(id =>
        id === pending.value || list.some(task => task.id === id)
      )
      lastSubmitted.value = null
    })

    // On failure, bring back tasks whose delete failed and restore the add form
    watch(() => props.error, (msg) => {
      if (!msg) return
      hiddenIds.value = hiddenIds.value.filter(id => id === pending.value)
      if (lastSubmitted.value && !newTask.value.title) {
        newTask.value = { ...lastSubmitted.value }
      }
      lastSubmitted.value = null
    })

    const close = () => {
      commitDelete()
      emit('close')
    }

    onBeforeUnmount(commitDelete)

    const handleAddTask = () => {
      if (newTask.value.title.trim() && newTask.value.dueDate) {
        const payload = {
          title: newTask.value.title.trim(),
          priority: newTask.value.priority,
          dueDate: newTask.value.dueDate
        }
        lastSubmitted.value = { ...payload }
        emit('add-task', payload)
        newTask.value = {
          title: '',
          priority: 'medium',
          dueDate: ''
        }
      }
    }

    const formatDueDate = (dateString) => {
      const diffDays = daysUntil(dateString)
      if (diffDays === null) return formatDate(dateString)

      if (diffDays === 0) return t('tasks.today')
      if (diffDays === 1) return t('tasks.tomorrow')
      if (diffDays === -1) return t('tasks.yesterday')
      if (diffDays < 0) return t('tasks.daysAgo', { count: Math.abs(diffDays) })
      if (diffDays < 7) return t('tasks.inDays', { count: diffDays })

      const sameYear = String(dateString).slice(0, 4) === String(new Date().getFullYear())
      return formatDate(dateString, {
        month: 'short',
        day: 'numeric',
        year: sameYear ? undefined : 'numeric'
      })
    }

    const getStatusClass = (dueDate, status) => {
      if (status === 'completed') return 'completed'
      const diffDays = daysUntil(dueDate)
      if (diffDays === null) return 'upcoming'
      if (diffDays < 0) return 'overdue'
      if (diffDays <= 1) return 'urgent'
      return 'upcoming'
    }

    const getStatusText = (dueDate, status) => {
      const statusClass = getStatusClass(dueDate, status)
      if (statusClass === 'completed') return t('tasks.statusCompleted')
      if (statusClass === 'overdue') return t('tasks.statusOverdue')
      if (statusClass === 'urgent') return t('tasks.statusDueSoon')
      return t('tasks.statusUpcoming')
    }

    const translatePriority = (priority) => {
      const priorityMap = {
        'high': t('priority.high'),
        'medium': t('priority.medium'),
        'low': t('priority.low')
      }
      return priorityMap[priority] || priority
    }

    return {
      t,
      newTask,
      sortedTasks,
      pending,
      close,
      handleAddTask,
      requestDelete,
      undoDelete,
      formatDueDate,
      getStatusClass,
      getStatusText,
      translatePriority
    }
  }
}
</script>

<style scoped>
.modal-body {
  padding: var(--space-8);
  overflow-y: auto;
  flex: 1;
}

.modal-footer {
  padding: var(--space-6) var(--space-8);
  border-top: 2px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-4);
}

.btn-secondary {
  padding: var(--space-3) var(--space-6);
  background: var(--color-surface-muted);
  color: var(--color-text-secondary);
  border: none;
  border-radius: var(--radius-md);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-secondary:hover {
  background: var(--color-border);
}

/* Task Form */
.task-form {
  background: var(--color-bg);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  margin-bottom: var(--space-6);
}

.form-row {
  display: flex;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
}

.form-row:last-child {
  margin-bottom: 0;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  flex: 1;
}

.form-group.flex-1 {
  flex: 1;
}

.form-group-btn {
  display: flex;
  align-items: flex-end;
}

label {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text-secondary);
}

.task-input,
.task-select {
  padding: var(--space-3);
  border: 2px solid var(--color-border);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  transition: border-color 0.2s ease;
  font-family: inherit;
}

.task-input:focus,
.task-select:focus {
  outline: none;
  border-color: #667eea;
}

.task-select {
  cursor: pointer;
  background: var(--color-surface);
}

.task-add-btn {
  padding: var(--space-3) 1.75rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: var(--color-surface);
  border: none;
  border-radius: var(--radius-md);
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease, opacity 0.2s ease;
  white-space: nowrap;
  height: fit-content;
}

.task-add-btn:hover:not(:disabled) {
  transform: translateY(-2px);
}

.task-add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.tasks-divider {
  height: 1px;
  background: var(--color-border);
  margin: var(--space-8) 0;
}

.no-tasks {
  text-align: center;
  padding: var(--space-12);
  color: var(--color-text-muted);
  font-size: 1.1rem;
  font-style: italic;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.task-item {
  background: var(--color-surface);
  border: 2px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-4) var(--space-5);
  transition: all var(--transition-fast);
}

.task-item:hover {
  border-color: var(--color-border-strong);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.task-item.priority-high {
  border-left: 4px solid #dc2626;
}

.task-item.priority-medium {
  border-left: 4px solid #f59e0b;
}

.task-item.priority-low {
  border-left: 4px solid var(--color-primary);
}

.task-item.completed {
  opacity: 0.6;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--space-3);
  gap: var(--space-4);
}

.task-check-title {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex: 1;
}

.task-checkbox {
  width: 20px;
  height: 20px;
  cursor: pointer;
  accent-color: #667eea;
  flex-shrink: 0;
}

.task-title {
  flex: 1;
  cursor: pointer;
  user-select: none;
  color: var(--color-text);
  font-size: var(--text-base);
  font-weight: 600;
  line-height: 1.4;
}

.task-item.completed .task-title {
  text-decoration: line-through;
  color: var(--color-text-muted);
}

.task-delete-btn {
  width: 28px;
  height: 28px;
  background: #ef4444;
  color: var(--color-surface);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--text-lg);
  line-height: 1;
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  flex-shrink: 0;
}

.task-delete-btn:hover {
  background: #dc2626;
  transform: scale(1.1);
}

.task-error {
  background: var(--color-danger-soft);
  color: var(--color-danger);
  border-radius: var(--radius-md);
  padding: var(--space-3) var(--space-4);
  margin-bottom: var(--space-4);
  font-size: var(--text-sm);
}

.undo-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin: 0 var(--space-8) var(--space-4);
  padding: var(--space-3) var(--space-4);
  background: var(--color-text);
  color: var(--color-surface);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
}

.undo-btn {
  background: none;
  border: none;
  color: var(--color-surface);
  font-weight: 700;
  text-decoration: underline;
  cursor: pointer;
}

.task-footer {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.priority-badge {
  font-size: 0.688rem;
  font-weight: 600;
  text-transform: uppercase;
  padding: var(--space-1) 0.625rem;
  border-radius: 4px;
  letter-spacing: 0.025em;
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

.task-due-date {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}

.task-due-date svg {
  color: var(--color-text-muted);
}

.status-badge {
  font-size: var(--text-xs);
  font-weight: 600;
  padding: var(--space-1) 0.625rem;
  border-radius: 4px;
  margin-left: auto;
}

.status-badge.overdue {
  background: #fecaca;
  color: #991b1b;
}

.status-badge.urgent {
  background: #fed7aa;
  color: #92400e;
}

.status-badge.upcoming {
  background: #dbeafe;
  color: #1e40af;
}

.status-badge.completed {
  background: #d1fae5;
  color: #065f46;
}

</style>
