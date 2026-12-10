<script setup>
import NavIcon from './NavIcon.vue'
import { useSidebar } from '../composables/useSidebar'
import { useI18n } from '../composables/useI18n'

const { collapsed, isNarrow, toggle } = useSidebar()
const { t } = useI18n()

const groups = [
  { id: 'overview', label: null, items: [
    { to: '/', key: 'nav.overview', icon: 'dashboard', exact: true }
  ] },
  { id: 'operations', label: 'nav.groups.operations', items: [
    { to: '/inventory', key: 'nav.inventory', icon: 'inventory' },
    { to: '/orders', key: 'nav.orders', icon: 'orders' },
    { to: '/backlog', key: 'nav.backlog', icon: 'alert' },
    { to: '/restocking', key: 'nav.restocking', icon: 'truck' }
  ] },
  { id: 'analytics', label: 'nav.groups.analytics', items: [
    { to: '/spending', key: 'nav.finance', icon: 'finance' },
    { to: '/demand', key: 'nav.demandForecast', icon: 'trend' },
    { to: '/reports', key: 'nav.reports', icon: 'reports' }
  ] }
]
</script>

<template>
  <aside class="sidebar" :class="{ 'is-collapsed': collapsed }">
    <div class="sidebar-brand">
      <span class="brand-mark" aria-hidden="true">{{ t('nav.companyName').charAt(0) }}</span>
      <span class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
      </span>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.mainNavigation')">
      <div v-for="group in groups" :key="group.id" class="nav-group">
        <div v-if="group.label" class="nav-group-label">{{ t(group.label) }}</div>
        <router-link
          v-for="item in group.items"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :exact-active-class="item.exact ? 'is-active' : ''"
          :active-class="item.exact ? '' : 'is-active'"
          :title="collapsed ? t(item.key) : null"
          :aria-label="collapsed ? t(item.key) : null"
        >
          <NavIcon :name="item.icon" />
          <span class="nav-label">{{ t(item.key) }}</span>
        </router-link>
      </div>
    </nav>

    <div v-if="!isNarrow" class="sidebar-footer">
      <button
        type="button"
        class="nav-item collapse-toggle"
        :aria-expanded="String(!collapsed)"
        :aria-label="collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
        :title="collapsed ? t('nav.expandSidebar') : null"
        @click="toggle"
      >
        <NavIcon :name="collapsed ? 'expand' : 'collapse'" />
        <span class="nav-label">{{ t('nav.collapseSidebar') }}</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  width: var(--sidebar-width);
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  transition: width var(--transition-fast);
  overflow: hidden;
  z-index: 30;
}
.sidebar.is-collapsed { width: var(--sidebar-width-collapsed); }

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: var(--topbar-height);
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  flex-shrink: 0;
}
.brand-mark {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  border-radius: var(--radius-md);
  background: var(--color-text);
  color: var(--color-surface);
  font-weight: var(--weight-semibold);
}
.brand-text { display: flex; flex-direction: column; min-width: 0; }
.brand-name {
  font-weight: var(--weight-semibold);
  color: var(--color-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav { flex: 1; overflow-y: auto; overflow-x: hidden; padding: var(--space-4) var(--space-3); }
.nav-group + .nav-group { margin-top: var(--space-5); }
.nav-group-label {
  padding: 0 var(--space-3);
  margin-bottom: var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  white-space: nowrap;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  height: 36px;
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-md);
  background: none;
  font: inherit;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  color: var(--color-text-secondary);
  text-decoration: none;
  cursor: pointer;
  transition: background var(--transition-fast), color var(--transition-fast);
}
.nav-item + .nav-item { margin-top: 2px; }
.nav-item:hover { background: var(--color-surface-muted); color: var(--color-text); }
.nav-item.is-active { background: var(--color-primary-soft); color: var(--color-primary); }
.nav-item .nav-icon { flex-shrink: 0; }
.nav-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.sidebar-footer { padding: var(--space-3); border-top: 1px solid var(--color-border); flex-shrink: 0; }

.is-collapsed .brand-text,
.is-collapsed .nav-label,
.is-collapsed .nav-group-label { display: none; }
.is-collapsed .sidebar-brand { justify-content: center; padding-left: 0; padding-right: 0; }
.is-collapsed .nav-item { justify-content: center; padding: 0; }
.is-collapsed .nav-group + .nav-group { margin-top: var(--space-3); padding-top: var(--space-3); border-top: 1px solid var(--color-border); }
</style>
