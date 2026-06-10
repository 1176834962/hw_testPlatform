export const STEP_TYPE_LABELS = {
  use_locator: '使用定位',
  open_app: '打开 App',
  wait: '等待',
  assert: '断言',
}

export const ACTION_LABELS = {
  click: '点击',
  input: '输入',
  swipe: '滑动',
  long_press: '长按',
  clear: '清空',
}

export const ELEMENT_TYPE_LABELS = {
  button: '按钮',
  input: '输入框',
  text: '文本',
  list_item: '列表项',
  image: '图像模板',
  other: '其他',
}

export const PLATFORM_LABELS = {
  cloud_app: 'Cloud App',
  partner_app: 'Partner App',
  business_web: 'Business Web',
  other: '其他',
}

export const RUN_STATUS_LABELS = {
  pending: '待运行',
  running: '运行中',
  completed: '已完成',
  failed: '失败',
  skipped: '已跳过',
  cancelled: '已取消',
}

export const APP_KEY_LABELS = {
  cloud_app: 'Cloud App（pre）',
  partner_app: 'Partner App（pre）',
}

export function formatLocatorLabel(locator) {
  const text = (locator || '').trim()
  const image = text.match(/^image:(.+)$/i)
  if (image) return image[1]
  return text || '—'
}

export function summarizeStep(step) {
  if (step.step_type === 'use_locator') {
    const action = ACTION_LABELS[step.action] || step.action
    const ref = step.locator_sheet_name
      ? `[${step.locator_sheet_name}] ${step.locator_name}`
      : step.locator_name
    let extra = ''
    try {
      const params = JSON.parse(step.params_json || '{}')
      if (step.action === 'input' && params.text) extra = `：${params.text}`
      if (step.action === 'swipe' && params.direction) extra = `：${params.direction}`
    } catch {
      /* ignore */
    }
    return `${action} ${ref}${extra}`
  }
  if (step.step_type === 'open_app') {
    try {
      const params = JSON.parse(step.params_json || '{}')
      const appLabel = APP_KEY_LABELS[params.app_key] || params.app_key || ''
      return `打开 App → ${appLabel}`
    } catch {
      return '打开 App'
    }
  }
  if (step.step_type === 'wait') {
    try {
      const params = JSON.parse(step.params_json || '{}')
      return `等待 ${params.seconds || 0} 秒`
    } catch {
      return '等待'
    }
  }
  if (step.step_type === 'assert') {
    const ref = step.locator_sheet_name
      ? `[${step.locator_sheet_name}] ${step.locator_name}`
      : step.locator_name
    return ref ? `断言画面包含图像 → ${ref}` : '断言画面包含图像'
  }
  return step.step_type
}
