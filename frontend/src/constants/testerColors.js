/** 测试人员饼图配色（可由 /api/users/testers 动态覆盖） */
const DEFAULT_COLORS = {
  郑志: '#2b6cb0',
  史山来: '#00a896',
  李杰: '#66bb6a',
  丘其超: '#e6a23c',
}

let dynamicMap = {}

export function setTesterColorMap(map) {
  dynamicMap = map || {}
}

export function colorForTester(name) {
  return dynamicMap[name] || DEFAULT_COLORS[name] || '#94a3b8'
}
