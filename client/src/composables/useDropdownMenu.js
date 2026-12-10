import { ref, nextTick, onMounted, onBeforeUnmount } from 'vue'

// Accessible dropdown menu behaviour: keyboard open/navigation, Escape,
// close on focus leaving the container, and close on outside click.
export function useDropdownMenu() {
  const rootRef = ref(null)
  const triggerRef = ref(null)
  const menuRef = ref(null)
  const isOpen = ref(false)

  const getItems = () =>
    menuRef.value ? Array.from(menuRef.value.querySelectorAll('[role^="menuitem"]')) : []

  const focusItem = (index) => {
    const items = getItems()
    if (!items.length) return
    items[(index + items.length) % items.length].focus()
  }

  const open = async (focusFirst = false) => {
    isOpen.value = true
    if (focusFirst) {
      await nextTick()
      focusItem(0)
    }
  }

  const close = (returnFocus = false) => {
    isOpen.value = false
    if (returnFocus) triggerRef.value?.focus()
  }

  const toggle = () => (isOpen.value ? close() : open())

  const onTriggerKeydown = (event) => {
    if (['Enter', ' ', 'ArrowDown'].includes(event.key)) {
      event.preventDefault()
      if (isOpen.value && event.key !== 'ArrowDown') close()
      else open(true)
    } else if (event.key === 'Escape' && isOpen.value) {
      close()
    }
  }

  const onMenuKeydown = (event) => {
    const items = getItems()
    const current = items.indexOf(document.activeElement)
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      focusItem(current + 1)
    } else if (event.key === 'ArrowUp') {
      event.preventDefault()
      focusItem(current - 1)
    } else if (event.key === 'Home') {
      event.preventDefault()
      focusItem(0)
    } else if (event.key === 'End') {
      event.preventDefault()
      focusItem(items.length - 1)
    } else if (event.key === 'Escape') {
      event.preventDefault()
      close(true)
    } else if (event.key === 'Tab') {
      close()
    }
  }

  const onFocusout = (event) => {
    const next = event.relatedTarget
    if (next && rootRef.value && !rootRef.value.contains(next)) close()
  }

  const onDocumentClick = (event) => {
    if (isOpen.value && rootRef.value && !rootRef.value.contains(event.target)) close()
  }

  onMounted(() => document.addEventListener('click', onDocumentClick))
  onBeforeUnmount(() => document.removeEventListener('click', onDocumentClick))

  return {
    rootRef, triggerRef, menuRef, isOpen,
    open, close, toggle, onTriggerKeydown, onMenuKeydown, onFocusout
  }
}
