import { computed, ref, watch } from 'vue'
import {
  REQUIREMENT_TABLE_COLUMNS,
  getColumnMeta,
  getDefaultColumnOrder,
  finalizeColumnOrder,
  resolveColumnOrder,
} from '../constants/requirementColumns'

const STORAGE_PREFIX = 'requirements-table-columns'

function storageKey(username) {
  return `${STORAGE_PREFIX}:${username || 'default'}`
}

function loadSaved(username) {
  try {
    const raw = localStorage.getItem(storageKey(username))
    if (!raw) return null
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : null
  } catch {
    return null
  }
}

function saveOrder(username, order) {
  localStorage.setItem(storageKey(username), JSON.stringify(order))
}

export function useRequirementColumns(getIncludeActions) {
  const draftOrder = ref([])
  const appliedOrder = ref([])
  const panelOpen = ref(false)

  function includeActions() {
    return typeof getIncludeActions === 'function'
      ? getIncludeActions()
      : !!getIncludeActions?.value
  }

  function init(username) {
    const saved = loadSaved(username)
    const order = resolveColumnOrder(saved, { includeActions: includeActions() })
    appliedOrder.value = order
    draftOrder.value = [...order]
  }

  const visibleColumns = computed(() =>
    appliedOrder.value
      .map((id) => getColumnMeta(id))
      .filter(Boolean)
  )

  const configurableColumns = computed(() => {
    const visibleSet = new Set(draftOrder.value)
    return REQUIREMENT_TABLE_COLUMNS.filter((c) => !c.locked).map((c) => ({
      ...c,
      visible: visibleSet.has(c.id),
    }))
  })

  function openPanel() {
    draftOrder.value = [...appliedOrder.value]
    panelOpen.value = true
  }

  function closePanel() {
    panelOpen.value = false
    draftOrder.value = [...appliedOrder.value]
  }

  function toggleColumn(id) {
    const meta = getColumnMeta(id)
    if (!meta || meta.locked) return
    if (draftOrder.value.includes(id)) {
      draftOrder.value = draftOrder.value.filter((x) => x !== id)
    } else {
      const next = [...draftOrder.value]
      const actionIdx = next.indexOf('actions')
      if (actionIdx >= 0) next.splice(actionIdx, 0, id)
      else next.push(id)
      draftOrder.value = finalizeColumnOrder(next, includeActions())
    }
  }

  function apply(username) {
    const order = finalizeColumnOrder(draftOrder.value, includeActions())
    appliedOrder.value = order
    draftOrder.value = [...order]
    saveOrder(username, order)
    panelOpen.value = false
  }

  function resetDraft() {
    draftOrder.value = getDefaultColumnOrder(includeActions())
  }

  watch(
    () => includeActions(),
    () => {
      appliedOrder.value = finalizeColumnOrder(appliedOrder.value, includeActions())
      if (!panelOpen.value) {
        draftOrder.value = [...appliedOrder.value]
      }
    }
  )

  return {
    panelOpen,
    visibleColumns,
    configurableColumns,
    init,
    openPanel,
    closePanel,
    toggleColumn,
    apply,
    resetDraft,
  }
}
