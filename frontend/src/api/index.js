import axios from 'axios'
import { message } from '../utils/message'
import router from '../router'

// 开发可设 VITE_API_BASE_URL 直连服务器（绕过 Vite 代理，与 curl 同路径）
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err.response?.status
    const detail = err.response?.data?.detail || '请求失败'
    if (status === 401 && !err.config?.url?.includes('/public')) {
      localStorage.removeItem('token')
      router.push('/login')
    }
    if (status !== 401) {
      message.error(typeof detail === 'string' ? detail : JSON.stringify(detail))
    }
    return Promise.reject(err)
  }
)

export const dashboardApi = {
  overview: () => api.get('/dashboard/overview'),
  stats: () => api.get('/dashboard/stats'),
  /** 人员模块全量统计，首次可能 1～2 分钟 */
  personnel: () =>
    api.get('/dashboard/personnel', { timeout: 300000 }),
}

export const authApi = {
  login: (username, password) =>
    api.post('/auth/login/json', { username, password }),
  me: () => api.get('/auth/me'),
}

export const userApi = {
  list: () => api.get('/users'),
  create: (data) => api.post('/users', data),
  update: (id, data) => api.patch(`/users/${id}`, data),
  remove: (id) => api.delete(`/users/${id}`),
}

export const testerApi = {
  list: () => api.get('/users/testers'),
}

export const statusApi = {
  list: () => api.get('/statuses'),
  listPublic: () => api.get('/statuses/public'),
  create: (data) => api.post('/statuses', data),
  remove: (id) => api.delete(`/statuses/${id}`),
}

export const requirementApi = {
  list: (keyword = '', tester = '') =>
    api.get('/requirements', { params: { keyword, tester: tester || undefined } }),
  listPublic: (keyword = '', tester = '') =>
    api.get('/requirements/public', { params: { keyword, tester: tester || undefined } }),
  create: (data) => api.post('/requirements', data),
  update: (id, data) => api.patch(`/requirements/${id}`, data),
  remove: (id) => api.delete(`/requirements/${id}`),
}

export const documentApi = {
  list: (keyword = '') => api.get('/documents', { params: { keyword } }),
  create: (data) => api.post('/documents', data),
  update: (id, data) => api.patch(`/documents/${id}`, data),
  remove: (id) => api.delete(`/documents/${id}`),
}

export const retrospectiveApi = {
  list: () => api.get('/retrospectives'),
  get: (yearMonth) => api.get(`/retrospectives/${yearMonth}`),
  /** 创建时会从项目管理+禅道拉取规模表，可能需 30s～2min */
  create: (data) => api.post('/retrospectives', data, { timeout: 300000 }),
  update: (yearMonth, data) => api.patch(`/retrospectives/${yearMonth}`, data),
  updateTodos: (yearMonth, todos) =>
    api.patch(`/retrospectives/${yearMonth}/todos`, { todos }),
  updateProblems: (yearMonth, problems) =>
    api.patch(`/retrospectives/${yearMonth}/problems`, { problems }),
  remove: (yearMonth) => api.delete(`/retrospectives/${yearMonth}`),
}

export const platformApi = {
  list: (params = {}) => api.get('/platforms', { params }),
  create: (data) => api.post('/platforms', data),
  update: (id, data) => api.patch(`/platforms/${id}`, data),
  remove: (id) => api.delete(`/platforms/${id}`),
}

export const automationApi = {
  getMeta: () => api.get('/automation/meta'),
  listLocatorSheets: (keyword = '') =>
    api.get('/automation/locator-sheets', { params: { keyword } }),
  createLocatorSheet: (data) => api.post('/automation/locator-sheets', data),
  getLocatorSheet: (id) => api.get(`/automation/locator-sheets/${id}`),
  removeLocatorSheet: (id) => api.delete(`/automation/locator-sheets/${id}`),
  listLocatorEntries: (params = {}) => api.get('/automation/locator-entries', { params }),
  createLocatorEntry: (sheetId, data) =>
    api.post(`/automation/locator-sheets/${sheetId}/entries`, data),
  updateLocatorEntry: (sheetId, entryId, data) =>
    api.patch(`/automation/locator-sheets/${sheetId}/entries/${entryId}`, data),
  removeLocatorEntry: (sheetId, entryId) =>
    api.delete(`/automation/locator-sheets/${sheetId}/entries/${entryId}`),
  reorderLocatorEntries: (sheetId, ids) =>
    api.post(`/automation/locator-sheets/${sheetId}/entries/reorder`, { ids }),
  listProjects: (keyword = '') => api.get('/automation/projects', { params: { keyword } }),
  createProject: (data) => api.post('/automation/projects', data),
  getProject: (id) => api.get(`/automation/projects/${id}`),
  removeProject: (id) => api.delete(`/automation/projects/${id}`),
  createProjectStep: (projectId, data) =>
    api.post(`/automation/projects/${projectId}/steps`, data),
  updateProjectStep: (projectId, stepId, data) =>
    api.patch(`/automation/projects/${projectId}/steps/${stepId}`, data),
  removeProjectStep: (projectId, stepId) =>
    api.delete(`/automation/projects/${projectId}/steps/${stepId}`),
  reorderProjectSteps: (projectId, ids) =>
    api.post(`/automation/projects/${projectId}/steps/reorder`, { ids }),
  listRuns: (params = {}) => api.get('/automation/runs', { params }),
  getRun: (id) => api.get(`/automation/runs/${id}`),
  triggerProjectRun: (projectId, data = {}) =>
    api.post(`/automation/projects/${projectId}/runs`, data),
  updateRun: (runId, data) => api.patch(`/automation/runs/${runId}`, data),
  removeRun: (runId) => api.delete(`/automation/runs/${runId}`),
  clearRuns: () => api.delete('/automation/runs'),
}

const LOCATOR_AGENT_BASE =
  import.meta.env.VITE_LOCATOR_AGENT_URL || 'http://127.0.0.1:8765'

async function agentFetch(path, options = {}, timeoutMs = 30000) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    const resp = await fetch(`${LOCATOR_AGENT_BASE}${path}`, {
      ...options,
      signal: controller.signal,
    })
    const data = await resp.json().catch(() => ({}))
    if (!resp.ok) {
      throw new Error(data.detail || '定位助手请求失败')
    }
    return data
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('本机助手响应超时，请确认步骤是否过长或设备是否正常')
    }
    throw err
  } finally {
    clearTimeout(timer)
  }
}

export const locatorAgentApi = {
  status: () => agentFetch('/api/status'),
  screenshot: () => agentFetch('/api/screenshot'),
  locate: (x, y, options = {}) =>
    agentFetch('/api/locate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ x, y, ...options }),
    }),
  executeRun: (payload) =>
    agentFetch(
      '/api/execute',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      },
      600000
    ),
}

export default api
