/** 将 Base64 PNG 转为可在 img 中使用的 data URL。 */
export function toPngDataUrl(base64) {
  const raw = (base64 || '').trim()
  if (!raw) return ''
  if (raw.startsWith('data:')) return raw
  return `data:image/png;base64,${raw}`
}
