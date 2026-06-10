/** 项目管理表格可配置列（id 与后端字段对应） */

export const REQUIREMENT_TABLE_COLUMNS = [
  { id: 'name', label: '需求名称', locked: true },
  { id: 'progress_status', label: '版本进度', defaultVisible: true },
  { id: 'testers', label: '测试人员', defaultVisible: true },
  { id: 'round1_review_date', label: '一轮评审', defaultVisible: true },
  { id: 'round2_review_date', label: '二轮评审', defaultVisible: true },
  { id: 'case_review_time', label: '用例时间', defaultVisible: true },
  { id: 'submit_test_time', label: '提测时间', defaultVisible: true },
  { id: 'smoke_pass_time', label: '验收时间', defaultVisible: true },
  { id: 'test_complete_time', label: '测试完成', defaultVisible: true },
  { id: 'online_time', label: '上线时间', defaultVisible: true },
  { id: 'doc_link', label: '文档', defaultVisible: true },
  { id: 'remark', label: '备注', defaultVisible: false },
  { id: 'actions', label: '操作', locked: true, editOnly: true },
]

const COLUMN_MAP = Object.fromEntries(
  REQUIREMENT_TABLE_COLUMNS.map((c) => [c.id, c])
)

export function getDefaultColumnOrder(includeActions) {
  const ids = REQUIREMENT_TABLE_COLUMNS.filter((c) => {
    if (c.locked && c.id === 'actions') return includeActions
    if (c.locked) return true
    return c.defaultVisible !== false
  }).map((c) => c.id)
  return ids
}

export function getColumnMeta(id) {
  return COLUMN_MAP[id]
}

/** 固定首尾，保留用户列顺序，不自动补回已隐藏的列 */
export function finalizeColumnOrder(order, includeActions) {
  const valid = new Set(REQUIREMENT_TABLE_COLUMNS.map((c) => c.id))
  const seen = new Set()
  const middle = []
  for (const id of order || []) {
    if (id === 'name' || id === 'actions') continue
    if (!valid.has(id) || seen.has(id)) continue
    seen.add(id)
    middle.push(id)
  }
  return ['name', ...middle, ...(includeActions ? ['actions'] : [])]
}

/** 读取已保存配置；无保存时用默认列 */
export function resolveColumnOrder(savedIds, { includeActions }) {
  if (!Array.isArray(savedIds) || !savedIds.length) {
    return getDefaultColumnOrder(includeActions)
  }
  const savedSet = new Set(savedIds)
  const order = [...savedIds]
  // 仅补充后续版本新增的默认显示列（不恢复用户主动隐藏的列）
  for (const col of REQUIREMENT_TABLE_COLUMNS) {
    if (col.locked || col.defaultVisible === false) continue
    if (!savedSet.has(col.id)) order.push(col.id)
  }
  return finalizeColumnOrder(order, includeActions)
}
