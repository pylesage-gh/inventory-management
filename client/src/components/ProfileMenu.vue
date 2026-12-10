<template>
  <div ref="rootRef" class="profile-menu" @focusout="onFocusout">
    <button
      ref="triggerRef"
      type="button"
      class="profile-button"
      aria-haspopup="menu"
      :aria-expanded="isDropdownOpen"
      :aria-label="currentUser.name"
      @click="toggle"
      @keydown="onTriggerKeydown"
    >
      <div class="avatar">
        {{ getInitials(currentUser.name) }}
      </div>
      <span class="profile-name">{{ currentUser.name }}</span>
      <svg
        class="chevron"
        :class="{ 'chevron-open': isDropdownOpen }"
        width="16"
        height="16"
        viewBox="0 0 16 16"
        fill="none"
      >
        <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>

    <div v-if="isDropdownOpen" ref="menuRef" class="dropdown-menu" role="menu" @keydown="onMenuKeydown">
      <div class="dropdown-header">
        <div class="avatar-large">
          {{ getInitials(currentUser.name) }}
        </div>
        <div class="user-info">
          <div class="user-name">{{ currentUser.name }}</div>
          <div class="user-email">{{ currentUser.email }}</div>
        </div>
      </div>

      <div class="dropdown-divider" role="separator"></div>

      <button
        type="button"
        role="menuitem"
        class="dropdown-item"
        @click="showProfileDetails"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M9 9C10.6569 9 12 7.65685 12 6C12 4.34315 10.6569 3 9 3C7.34315 3 6 4.34315 6 6C6 7.65685 7.34315 9 9 9Z" stroke="currentColor" stroke-width="1.5"/>
          <path d="M15 15C15 12.7909 12.3137 11 9 11C5.68629 11 3 12.7909 3 15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        {{ t('profile.profileDetails') }}
      </button>

      <button
        type="button"
        role="menuitem"
        class="dropdown-item"
        @click="showTasks"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M15 3H3C2.44772 3 2 3.44772 2 4V14C2 14.5523 2.44772 15 3 15H15C15.5523 15 16 14.5523 16 14V4C16 3.44772 15.5523 3 15 3Z" stroke="currentColor" stroke-width="1.5"/>
          <path d="M6 7L8 9L12 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        {{ t('profile.myTasks') }}
        <span v-if="pendingTaskCount > 0" class="task-badge">{{ pendingTaskCount }}</span>
      </button>

      <div class="dropdown-divider" role="separator"></div>

      <button
        type="button"
        role="menuitem"
        class="dropdown-item logout"
        @click="handleLogout"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
          <path d="M7 15H4C3.44772 15 3 14.5523 3 14V4C3 3.44772 3.44772 3 4 3H7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          <path d="M11 12L15 9M15 9L11 6M15 9H7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        {{ t('profile.logout') }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useDropdownMenu } from '../composables/useDropdownMenu'
import { useAuth } from '../composables/useAuth'
import { useI18n } from '../composables/useI18n'

const { currentUser, logout, getInitials } = useAuth()
const { t } = useI18n()

const {
  rootRef, triggerRef, menuRef, isOpen: isDropdownOpen,
  close, toggle, onTriggerKeydown, onMenuKeydown, onFocusout
} = useDropdownMenu()
const emit = defineEmits(['show-profile-details', 'show-tasks'])

const pendingTaskCount = computed(() => {
  return currentUser.value.tasks.filter(task => task.status === 'pending').length
})

const showProfileDetails = () => {
  close(true)
  emit('show-profile-details')
}

const showTasks = () => {
  close(true)
  emit('show-tasks')
}

const handleLogout = () => {
  close()
  logout()
}
</script>

<style scoped>
.profile-menu { position: relative; }
.profile-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  height: 36px;
  padding: 0 var(--space-3) 0 var(--space-2);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: background var(--transition-fast), border-color var(--transition-fast);
  font-family: inherit;
}
.profile-button:focus-visible, .dropdown-item:focus-visible { outline: 2px solid var(--color-primary); outline-offset: -2px; }
.profile-button:hover { background: var(--color-surface-muted); border-color: var(--color-border-strong); }
.avatar, .avatar-large {
  border-radius: 50%;
  background: var(--color-primary);
  color: var(--color-on-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--weight-semibold);
  flex-shrink: 0;
}
.avatar { width: 24px; height: 24px; font-size: 0.6875rem; }
.avatar-large { width: 40px; height: 40px; font-size: var(--text-sm); }
.profile-name { font-size: var(--text-sm); font-weight: var(--weight-medium); color: var(--color-text); white-space: nowrap; }
.chevron { color: var(--color-text-muted); transition: transform var(--transition-fast); }
.chevron-open { transform: rotate(180deg); }

.dropdown-menu {
  position: absolute;
  top: calc(100% + var(--space-2));
  right: 0;
  min-width: 280px;
  max-width: calc(100vw - var(--space-8));
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  z-index: 1000;
  overflow: hidden;
}
.dropdown-header { padding: var(--space-4); display: flex; gap: var(--space-3); align-items: center; background: var(--color-bg); }
.user-info { flex: 1; min-width: 0; }
.user-name { font-weight: var(--weight-semibold); color: var(--color-text); font-size: var(--text-sm); margin-bottom: var(--space-1); }
.user-email { font-size: var(--text-xs); color: var(--color-text-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dropdown-divider { height: 1px; background: var(--color-border); margin: var(--space-2) 0; }
.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
  transition: background var(--transition-fast);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  color: var(--color-text-secondary);
}
.dropdown-item:hover { background: var(--color-surface-muted); }
.dropdown-item svg { color: var(--color-text-muted); flex-shrink: 0; }
.dropdown-item.logout, .dropdown-item.logout svg { color: var(--color-danger); }
.dropdown-item.logout:hover { background: var(--color-danger-soft); }
.task-badge {
  margin-left: auto;
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  padding: 0 var(--space-2);
  border-radius: var(--radius-full);
  min-width: 20px;
  text-align: center;
}

@media (max-width: 1279px) { .profile-name { display: none; } }
</style>
