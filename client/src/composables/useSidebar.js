import { ref, computed, onMounted, onBeforeUnmount } from 'vue'

const STORAGE_KEY = 'sidebar-collapsed'
const NARROW_QUERY = '(max-width: 1023px)'

const readStored = () => {
  try {
    return localStorage.getItem(STORAGE_KEY) === 'true'
  } catch {
    return false
  }
}

const userCollapsed = ref(readStored())
const isNarrow = ref(typeof window !== 'undefined' && window.matchMedia(NARROW_QUERY).matches)

export function useSidebar() {
  // Below 1024px the sidebar is always the icon rail.
  const collapsed = computed(() => userCollapsed.value || isNarrow.value)

  const toggle = () => {
    userCollapsed.value = !userCollapsed.value
    try {
      localStorage.setItem(STORAGE_KEY, String(userCollapsed.value))
    } catch {
      /* storage unavailable: keep in-memory state only */
    }
  }

  let mql
  const onChange = (e) => { isNarrow.value = e.matches }
  onMounted(() => {
    mql = window.matchMedia(NARROW_QUERY)
    isNarrow.value = mql.matches
    mql.addEventListener('change', onChange)
  })
  onBeforeUnmount(() => mql?.removeEventListener('change', onChange))

  return { collapsed, isNarrow, toggle }
}
