/** 本机 locator_agent 一键启动相关 */

export function getPlatformApiBase() {
  const env = import.meta.env.VITE_API_BASE_URL
  if (env) return env.replace(/\/$/, '')
  if (typeof window !== 'undefined') {
    return `${window.location.origin}/api`.replace(/\/$/, '')
  }
  return '/api'
}

export function bootstrapScriptUrl() {
  return `${getPlatformApiBase()}/automation/locator-agent/bootstrap.sh`
}

export function bootstrapCommand() {
  const api = getPlatformApiBase()
  return `curl -fsSL "${bootstrapScriptUrl()}" | LOCATOR_API_BASE="${api}" bash`
}

export function downloadMacStarter() {
  const api = getPlatformApiBase()
  const content = `#!/bin/bash
cd "$(dirname "$0")"
export LOCATOR_API_BASE="${api}"
curl -fsSL "${bootstrapScriptUrl()}" | bash
`
  const blob = new Blob([content], { type: 'application/x-sh' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = '启动本机助手.command'
  a.click()
  URL.revokeObjectURL(url)
}

export function downloadWindowsStarter() {
  const api = getPlatformApiBase()
  const batUrl = `${api}/automation/locator-agent/bootstrap.bat`
  const content = `@echo off
curl -fsSL "${batUrl}" -o "%TEMP%\\bootstrap-locator.bat"
call "%TEMP%\\bootstrap-locator.bat" "${api}"
`
  const blob = new Blob([content], { type: 'application/octet-stream' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = '启动本机助手.bat'
  a.click()
  URL.revokeObjectURL(url)
}

export async function copyBootstrapCommand() {
  const text = bootstrapCommand()
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text)
    return text
  }
  return text
}

export function detectOsHint() {
  const ua = navigator.userAgent || ''
  if (/Win/i.test(ua)) return 'windows'
  if (/Mac/i.test(ua)) return 'mac'
  return 'unix'
}
