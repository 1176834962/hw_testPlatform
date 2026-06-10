import { ref } from 'vue'

/** HTML5 拖拽排序：用于步骤列表、定位项列表等。 */
export function useDragReorder(getItems, applyOrder) {
  const draggingIndex = ref(null)
  const dragOverIndex = ref(null)

  function onDragStart(index) {
    draggingIndex.value = index
  }

  function onDragEnd() {
    draggingIndex.value = null
    dragOverIndex.value = null
  }

  function onDragOver(event, index) {
    event.preventDefault()
    dragOverIndex.value = index
  }

  function onDragLeave() {
    dragOverIndex.value = null
  }

  async function onDrop(index) {
    const from = draggingIndex.value
    onDragEnd()
    if (from === null || from === index) return
    const items = [...getItems()]
    const [moved] = items.splice(from, 1)
    items.splice(index, 0, moved)
    await applyOrder(items)
  }

  function rowClass(index) {
    return {
      'drag-over': dragOverIndex.value === index,
      dragging: draggingIndex.value === index,
    }
  }

  return {
    draggingIndex,
    onDragStart,
    onDragEnd,
    onDragOver,
    onDragLeave,
    onDrop,
    rowClass,
  }
}
