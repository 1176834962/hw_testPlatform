export const ENV_OPTIONS = [
  { value: 'test', label: '测试环境' },
  { value: 'pre', label: 'Pre环境' },
  { value: 'online', label: '线上环境' },
]

export const REGION_OPTIONS = [
  { value: 'none', label: '-' },
  { value: 'southeast_asia', label: '东南亚' },
  { value: 'europe', label: '欧洲' },
]

export const PLATFORM_OPTIONS = [
  { value: 'business', label: 'Business' },
  { value: 'cloud', label: 'Cloud' },
  { value: 'partner', label: 'Partner' },
  { value: 'iot', label: 'IoT' },
  { value: 'ops', label: 'Ops' },
]

export function envLabel(v) {
  return ENV_OPTIONS.find((o) => o.value === v)?.label || v
}
export function regionLabel(v) {
  return REGION_OPTIONS.find((o) => o.value === v)?.label || v
}
export function platformLabel(v) {
  return PLATFORM_OPTIONS.find((o) => o.value === v)?.label || v
}
