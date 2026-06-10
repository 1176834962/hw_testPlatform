<template>
  <div class="auto-page">
    <LocatorAgentBar />

    <div class="auto-tab-card">
      <div class="auto-tabs">
        <button
          type="button"
          class="auto-tab"
          :class="{ active: activeTab === 'projects' }"
          @click="switchTab('projects')"
        >
          自动化项目
        </button>
        <button
          type="button"
          class="auto-tab"
          :class="{ active: activeTab === 'runs' }"
          @click="switchTab('runs')"
        >
          运行记录
        </button>
        <button
          type="button"
          class="auto-tab"
          :class="{ active: activeTab === 'locators' }"
          @click="switchTab('locators')"
        >
          定位列表
        </button>
      </div>
    </div>

    <!-- 项目列表 -->
    <div v-show="activeTab === 'projects'" class="auto-panel">
      <div class="auto-panel-head">
        <div class="auto-panel-head-main">
          <h2 class="auto-panel-title">自动化项目</h2>
          <div class="auto-panel-search">
            <input
              v-model="projectKeyword"
              class="input auto-search"
              placeholder="搜索项目名称"
              @keyup.enter="loadProjects"
            />
            <button class="btn" @click="loadProjects">搜索</button>
          </div>
        </div>
        <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreateProject">+ 新增项目</button>
      </div>
      <div class="auto-panel-body">
        <div class="table-wrap loading-overlay" :class="{ 'is-loading': projectsLoading }">
          <table v-if="projects.length || projectsLoading" class="data-table">
            <thead>
              <tr>
                <th>项目</th>
                <th style="width: 88px">步骤</th>
                <th style="width: 220px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in projects" :key="row.id">
                <td>
                  <div class="auto-name-cell">
                    <strong>{{ row.name }}</strong>
                    <span>{{ row.description || '暂无说明' }}</span>
                  </div>
                </td>
                <td>{{ row.step_count }} 步</td>
                <td>
                  <div class="auto-actions">
                    <router-link :to="`/automation/projects/${row.id}`" class="btn-link">详情</router-link>
                    <span v-if="auth.canEdit" class="auto-actions-divider" />
                    <button
                      v-if="auth.canEdit"
                      class="btn-link"
                      :disabled="runningProjectId === row.id"
                      @click="triggerRun(row)"
                    >
                      {{ runningProjectId === row.id ? '运行中…' : '运行' }}
                    </button>
                    <button
                      v-if="auth.canEdit"
                      class="btn-link danger"
                      @click="confirmDeleteProject(row.id)"
                    >
                      删除
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="auto-empty">
            <p class="auto-empty-title">还没有自动化项目</p>
            <p class="auto-empty-desc">点击右上角「新增项目」，进入详情后逐步添加步骤</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 运行记录 -->
    <div v-show="activeTab === 'runs'" class="auto-panel">
      <div class="auto-panel-head">
        <div class="auto-panel-head-main">
          <h2 class="auto-panel-title">运行记录</h2>
          <div class="auto-panel-search">
            <input
              v-model="runKeyword"
              class="input auto-search"
              placeholder="搜索项目名 / 操作人"
              @keyup.enter="loadRuns"
            />
            <button class="btn" @click="loadRuns">搜索</button>
          </div>
        </div>
        <button v-if="auth.canEdit && runs.length" class="btn danger-outline" @click="confirmClearRuns">
          清空全部
        </button>
      </div>
      <div class="auto-panel-body">
        <div class="table-wrap loading-overlay" :class="{ 'is-loading': runsLoading }">
          <table v-if="runs.length || runsLoading" class="data-table">
            <thead>
              <tr>
                <th style="width: 72px">ID</th>
                <th>项目</th>
                <th style="width: 72px">步骤</th>
                <th style="width: 110px">状态</th>
                <th style="width: 160px">开始时间</th>
                <th style="width: 100px">操作人</th>
                <th style="width: 120px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in runs" :key="row.id">
                <td><span class="auto-num">#{{ row.id }}</span></td>
                <td><strong>{{ row.project_name }}</strong></td>
                <td>{{ row.step_count }}</td>
                <td>
                  <span class="auto-status" :class="`auto-status-${row.status}`">
                    {{ runStatusLabel(row.status) }}
                  </span>
                </td>
                <td>{{ formatDateTime(row.started_at) }}</td>
                <td>{{ row.created_by || '—' }}</td>
                <td>
                  <div class="auto-actions">
                    <router-link :to="`/automation/runs/${row.id}`" class="btn-link">详情</router-link>
                    <template v-if="auth.canEdit">
                      <span class="auto-actions-divider" />
                      <button class="btn-link danger" @click="confirmDeleteRun(row)">删除</button>
                    </template>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="auto-empty">
            <p class="auto-empty-title">暂无运行记录</p>
            <p class="auto-empty-desc">在项目列表点击「运行」后，记录会出现在这里</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 定位列表 -->
    <div v-show="activeTab === 'locators'" class="auto-panel">
      <div class="auto-panel-head">
        <div class="auto-panel-head-main">
          <h2 class="auto-panel-title">定位列表</h2>
          <div class="auto-panel-search">
            <input
              v-model="keyword"
              class="input auto-search"
              placeholder="搜索定位集名称"
              @keyup.enter="loadSheets"
            />
            <button class="btn" @click="loadSheets">搜索</button>
          </div>
        </div>
        <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreateSheet">+ 新增定位集</button>
      </div>
      <div class="auto-panel-body">
        <div class="table-wrap loading-overlay" :class="{ 'is-loading': loading }">
          <table v-if="sheets.length || loading" class="data-table">
            <thead>
              <tr>
                <th>定位集</th>
                <th style="width: 88px">定位数</th>
                <th style="width: 140px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in sheets" :key="row.id">
                <td>
                  <div class="auto-name-cell">
                    <strong>{{ row.name }}</strong>
                    <span>{{ row.description || '暂无说明' }}</span>
                  </div>
                </td>
                <td>{{ row.entry_count }}</td>
                <td>
                  <div class="auto-actions">
                    <router-link :to="`/automation/locators/${row.id}`" class="btn-link">详情</router-link>
                    <span v-if="auth.canEdit" class="auto-actions-divider" />
                    <button
                      v-if="auth.canEdit"
                      class="btn-link danger"
                      @click="confirmDeleteSheet(row.id)"
                    >
                      删除
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="auto-empty">
            <p class="auto-empty-title">还没有定位集</p>
            <p class="auto-empty-desc">先创建定位集，再在详情里录入或从手机截取定位</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="projectModalVisible" class="modal-mask" @click.self="projectModalVisible = false">
      <div class="modal">
        <div class="modal-header">
          <span>新增自动化项目</span>
          <button class="btn-link" @click="projectModalVisible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>项目名称 *</label>
            <input v-model="projectForm.name" class="input" placeholder="如：Cloud 发起 → Partner 履约" />
          </div>
          <div class="form-row">
            <label>说明</label>
            <input v-model="projectForm.description" class="input" placeholder="流程用途简述" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="projectModalVisible = false">取消</button>
          <button class="btn btn-primary" :disabled="projectSaving" @click="saveProject">
            {{ projectSaving ? '创建中…' : '创建并进入详情' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="sheetModalVisible" class="modal-mask" @click.self="sheetModalVisible = false">
      <div class="modal">
        <div class="modal-header">
          <span>新增定位集</span>
          <button class="btn-link" @click="sheetModalVisible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>名称 *</label>
            <input v-model="sheetForm.name" class="input" placeholder="如：Cloud App 登录页" />
          </div>
          <div class="form-row">
            <label>说明</label>
            <input v-model="sheetForm.description" class="input" placeholder="用途简述" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="sheetModalVisible = false">取消</button>
          <button class="btn btn-primary" :disabled="sheetSaving" @click="saveSheet">
            {{ sheetSaving ? '创建中…' : '创建并进入详情' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import LocatorAgentBar from '../components/LocatorAgentBar.vue'
import { runProjectOnDevice } from '../utils/automationRun'
import { automationApi } from '../api'
import { RUN_STATUS_LABELS } from '../constants/automation'
import { useAuthStore } from '../stores/auth'
import { message } from '../utils/message'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const activeTab = ref('projects')

const sheets = ref([])
const projects = ref([])
const runs = ref([])
const loading = ref(false)
const projectsLoading = ref(false)
const runsLoading = ref(false)
const runningProjectId = ref(null)
const keyword = ref('')
const projectKeyword = ref('')
const runKeyword = ref('')
const sheetModalVisible = ref(false)
const projectModalVisible = ref(false)
const sheetSaving = ref(false)
const projectSaving = ref(false)

const sheetForm = reactive({
  name: '',
  description: '',
})

const projectForm = reactive({
  name: '',
  description: '',
})

function switchTab(tab) {
  activeTab.value = tab
  router.replace({ path: '/automation', query: { tab } })
}

function formatDateTime(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function runStatusLabel(value) {
  return RUN_STATUS_LABELS[value] || value
}

async function loadRuns() {
  runsLoading.value = true
  try {
    const { data } = await automationApi.listRuns({ keyword: runKeyword.value })
    runs.value = data
  } finally {
    runsLoading.value = false
  }
}

async function confirmDeleteRun(row) {
  if (!window.confirm(`确定删除运行记录 #${row.id}（${row.project_name}）？`)) return
  await automationApi.removeRun(row.id)
  message.success('已删除')
  await loadRuns()
}

async function confirmClearRuns() {
  if (!window.confirm('确定清空全部运行记录？此操作不可恢复。')) return
  const { data } = await automationApi.clearRuns()
  message.success(`已清空 ${data.deleted || 0} 条记录`)
  await loadRuns()
}

async function triggerRun(row) {
  if (!window.confirm(`确定在 USB 测试机上立即运行「${row.name}」？\n\n请确保本机助手已就绪（页面顶部绿点），手机已解锁`)) return
  if (!row.step_count) {
    message.error('项目暂无步骤，请先添加步骤')
    return
  }
  runningProjectId.value = row.id
  try {
    const run = await runProjectOnDevice(row.id)
    if (run.status === 'completed') {
      message.success('运行完成')
    } else {
      message.error(run.result_message || '运行失败')
    }
    router.push(`/automation/runs/${run.id}`)
  } catch (err) {
    message.error(err.message || '运行失败')
  } finally {
    runningProjectId.value = null
  }
}

async function loadProjects() {
  projectsLoading.value = true
  try {
    const { data } = await automationApi.listProjects(projectKeyword.value)
    projects.value = data
  } finally {
    projectsLoading.value = false
  }
}

function openCreateProject() {
  projectForm.name = ''
  projectForm.description = ''
  projectModalVisible.value = true
}

async function saveProject() {
  if (!projectForm.name.trim()) {
    message.error('请填写项目名称')
    return
  }
  projectSaving.value = true
  try {
    const { data } = await automationApi.createProject({
      name: projectForm.name.trim(),
      description: projectForm.description.trim(),
      remark: '',
    })
    projectModalVisible.value = false
    message.success('已创建')
    router.push(`/automation/projects/${data.id}`)
  } finally {
    projectSaving.value = false
  }
}

async function confirmDeleteProject(id) {
  if (!window.confirm('删除项目将同时删除所有步骤，确定继续？')) return
  await automationApi.removeProject(id)
  message.success('已删除')
  await loadProjects()
}

async function loadSheets() {
  loading.value = true
  try {
    const { data } = await automationApi.listLocatorSheets(keyword.value)
    sheets.value = data
  } finally {
    loading.value = false
  }
}

function openCreateSheet() {
  sheetForm.name = ''
  sheetForm.description = ''
  sheetModalVisible.value = true
}

async function saveSheet() {
  if (!sheetForm.name.trim()) {
    message.error('请填写名称')
    return
  }
  sheetSaving.value = true
  try {
    const { data } = await automationApi.createLocatorSheet({
      name: sheetForm.name.trim(),
      description: sheetForm.description.trim(),
      remark: '',
    })
    sheetModalVisible.value = false
    message.success('已创建')
    router.push(`/automation/locators/${data.id}`)
  } finally {
    sheetSaving.value = false
  }
}

async function confirmDeleteSheet(id) {
  if (!window.confirm('删除定位集将同时删除其下所有定位，确定继续？')) return
  await automationApi.removeLocatorSheet(id)
  message.success('已删除')
  await loadSheets()
}

watch(activeTab, (tab) => {
  if (tab === 'locators' && !sheets.value.length) loadSheets()
  if (tab === 'projects' && !projects.value.length) loadProjects()
  if (tab === 'runs' && !runs.value.length) loadRuns()
})

watch(
  () => route.query.tab,
  (tab) => {
    if (tab === 'locators' || tab === 'projects' || tab === 'runs') activeTab.value = tab
  }
)

onMounted(() => {
  const tab = route.query.tab
  if (tab === 'locators' || tab === 'projects' || tab === 'runs') {
    activeTab.value = tab
  }
  if (activeTab.value === 'locators') loadSheets()
  if (activeTab.value === 'projects') loadProjects()
  if (activeTab.value === 'runs') loadRuns()
})
</script>
