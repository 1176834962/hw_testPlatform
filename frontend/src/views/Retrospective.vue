<template>
  <div class="retro-page">
    <div class="retro-toolbar card">
      <div class="toolbar-left">
        <button class="btn" :disabled="!prevMonth" @click="switchMonth(prevMonth)">‹</button>
        <select v-model="currentMonth" class="input month-select" @change="loadDetail">
          <option v-for="m in monthOptions" :key="m.year_month" :value="m.year_month">
            {{ m.title || formatMonthLabel(m.year_month) }}
          </option>
        </select>
        <button class="btn" :disabled="!nextMonth" @click="switchMonth(nextMonth)">›</button>
      </div>
      <div class="toolbar-right">
        <button v-if="auth.canEdit && detail" class="btn" @click="openEdit">
          {{ editing ? '取消编辑' : '编辑' }}
        </button>
        <button v-if="auth.canEdit && editing" class="btn btn-primary" :disabled="saving" @click="save">
          {{ saving ? '保存中…' : '保存' }}
        </button>
        <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreate">+ 新建月份</button>
      </div>
    </div>

    <div v-if="loading" class="card retro-loading">加载中…</div>

    <template v-else-if="detail">
      <nav class="retro-nav card">
        <a href="#section-scale">一、规模</a>
        <a href="#section-online">二、线上问题</a>
        <a href="#section-problems">三、遇到的问题</a>
        <a href="#section-todos">四、TODO</a>
      </nav>

      <section id="section-scale" class="retro-section card">
        <div class="section-head">
          <h2>一、规模</h2>
          <a
            v-if="(editing ? form.scale_sheet_url : detail.scale_sheet_url)"
            :href="editing ? form.scale_sheet_url : detail.scale_sheet_url"
            target="_blank"
            rel="noopener"
            class="ext-link"
          >
            打开企业微信规模表 ↗
          </a>
        </div>
        <div v-if="editing" class="form-row inline-link">
          <label>规模表链接</label>
          <input v-model="form.scale_sheet_url" class="input" placeholder="https://..." />
        </div>

        <h3 class="sub-title">{{ detail.scale_completed_label }}</h3>
        <div class="table-wrap">
          <table class="data-table retro-table">
            <thead>
              <tr>
                <th>项目名称</th>
                <th style="width: 120px">上线时间</th>
                <th style="width: 160px">参与人</th>
                <th style="width: 100px">bug总数</th>
                <th style="width: 100px">状态</th>
                <th v-if="editing" style="width: 64px"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in (editing ? form.scale_completed : detail.scale_completed)" :key="'c'+idx">
                <td>
                  <input v-if="editing" v-model="row.project_name" class="input cell-input" />
                  <span v-else>{{ row.project_name }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.online_time" class="input cell-input" />
                  <span v-else>{{ row.online_time || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.participants" class="input cell-input" />
                  <span v-else>{{ row.participants || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.bug_count" class="input cell-input" />
                  <span v-else>{{ row.bug_count || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.status" class="input cell-input" />
                  <span v-else>{{ row.status || '—' }}</span>
                </td>
                <td v-if="editing">
                  <button class="btn-link danger" @click="removeRow('scale_completed', idx)">删</button>
                </td>
              </tr>
            </tbody>
          </table>
          <button v-if="editing" class="btn add-row-btn" @click="addRow('scale_completed')">+ 添加行</button>
        </div>

        <h3 class="sub-title">{{ detail.scale_planned_label }}</h3>
        <div class="table-wrap">
          <table class="data-table retro-table">
            <thead>
              <tr>
                <th>项目名称</th>
                <th style="width: 120px">上线时间</th>
                <th style="width: 160px">参与人</th>
                <th style="width: 100px">当前bug总数</th>
                <th style="width: 100px">状态</th>
                <th v-if="editing" style="width: 64px"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in (editing ? form.scale_planned : detail.scale_planned)" :key="'p'+idx">
                <td>
                  <input v-if="editing" v-model="row.project_name" class="input cell-input" />
                  <span v-else>{{ row.project_name }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.online_time" class="input cell-input" />
                  <span v-else>{{ row.online_time || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.participants" class="input cell-input" />
                  <span v-else>{{ row.participants || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.bug_count" class="input cell-input" />
                  <span v-else>{{ row.bug_count || '—' }}</span>
                </td>
                <td>
                  <input v-if="editing" v-model="row.status" class="input cell-input" />
                  <span v-else>{{ row.status || '—' }}</span>
                </td>
                <td v-if="editing">
                  <button class="btn-link danger" @click="removeRow('scale_planned', idx)">删</button>
                </td>
              </tr>
            </tbody>
          </table>
          <button v-if="editing" class="btn add-row-btn" @click="addRow('scale_planned')">+ 添加行</button>
        </div>
      </section>

      <section id="section-online" class="retro-section card">
        <div class="section-head">
          <h2>二、线上问题</h2>
          <a
            v-if="(editing ? form.online_issues_url : detail.online_issues_url)"
            :href="editing ? form.online_issues_url : detail.online_issues_url"
            target="_blank"
            rel="noopener"
            class="ext-link"
          >
            打开线上问题跟进表 ↗
          </a>
        </div>
        <div v-if="editing" class="form-row inline-link">
          <label>跟进表链接</label>
          <input v-model="form.online_issues_url" class="input" placeholder="https://..." />
        </div>
        <p v-else-if="!detail.online_issues_url" class="muted">暂未配置链接，可点击「编辑」补充。</p>
      </section>

      <section id="section-problems" class="retro-section card">
        <div class="section-head">
          <div>
            <h2>三、遇到的问题</h2>
            <p class="section-hint">开会过程中可随时记录，点击右侧「记录问题」即可编辑</p>
          </div>
          <div v-if="detail" class="section-actions">
            <template v-if="editingProblems">
              <button class="btn" @click="cancelProblemsEdit">取消</button>
              <button class="btn btn-primary" :disabled="savingProblems" @click="saveProblems">
                {{ savingProblems ? '保存中…' : '保存' }}
              </button>
            </template>
            <button v-else class="btn btn-primary" @click="startProblemsEdit">记录问题</button>
          </div>
        </div>
        <ol class="retro-list">
          <li v-for="(item, idx) in displayProblems" :key="'pr'+idx" class="list-item">
            <span class="list-index">{{ idx + 1 }}、</span>
            <input
              v-if="editingProblems"
              v-model="problemDraft[idx]"
              class="input list-input"
              placeholder="输入遇到的问题"
            />
            <input
              v-else-if="editing"
              v-model="form.problems[idx]"
              class="input list-input"
              placeholder="输入遇到的问题"
            />
            <span v-else class="list-text">{{ item }}</span>
            <button v-if="problemsEditable" class="btn-link danger" @click="removeProblemItem(idx)">删</button>
          </li>
        </ol>
        <button v-if="problemsEditable" class="btn add-row-btn" @click="addProblemItem">+ 添加问题</button>
        <p v-if="!problemsEditable && detail.problems.length === 0" class="muted">暂无记录，可点击「记录问题」开始记录</p>
      </section>

      <section id="section-todos" class="retro-section card">
        <div class="section-head">
          <div>
            <h2>四、TODO</h2>
            <p class="section-hint">开会过程中可随时记录待办，点击右侧「记录 TODO」即可编辑</p>
          </div>
          <div v-if="detail" class="section-actions">
            <template v-if="editingTodos">
              <button class="btn" @click="cancelTodosEdit">取消</button>
              <button class="btn btn-primary" :disabled="savingTodos" @click="saveTodos">
                {{ savingTodos ? '保存中…' : '保存' }}
              </button>
            </template>
            <button v-else class="btn btn-primary" @click="startTodosEdit">记录 TODO</button>
          </div>
        </div>
        <ol class="retro-list">
          <li v-for="(item, idx) in displayTodos" :key="'td'+idx" class="list-item">
            <span class="list-index">{{ idx + 1 }}、</span>
            <input
              v-if="editingTodos"
              v-model="todoDraft[idx]"
              class="input list-input"
              placeholder="输入待办事项"
            />
            <input
              v-else-if="editing"
              v-model="form.todos[idx]"
              class="input list-input"
              placeholder="输入待办事项"
            />
            <span v-else class="list-text">{{ item }}</span>
            <button v-if="todosEditable" class="btn-link danger" @click="removeTodoItem(idx)">删</button>
          </li>
        </ol>
        <button v-if="todosEditable" class="btn add-row-btn" @click="addTodoItem">+ 添加 TODO</button>
        <p v-if="!todosEditable && detail.todos.length === 0" class="muted">暂无记录，可点击「记录 TODO」开始记录</p>
      </section>
    </template>

    <div v-else class="card retro-empty">
      <p>暂无复盘文档</p>
      <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreate">创建首份复盘</button>
    </div>

    <div v-if="createVisible" class="modal-mask" @click.self="createVisible = false">
      <div class="modal">
        <div class="modal-header">
          <span>新建月度复盘</span>
          <button class="btn-link" @click="createVisible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>复盘月份 *</label>
            <input v-model="createForm.year_month" class="input" type="month" />
          </div>
          <div class="form-row">
            <label>标题</label>
            <input v-model="createForm.title" class="input" :placeholder="suggestedTitle" />
          </div>
          <p class="create-hint">创建时将自动从「项目管理」和禅道拉取当月规模表、下月规划表，生成后可在页面内手动修改。</p>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="createVisible = false" :disabled="creating">取消</button>
          <button class="btn btn-primary" :disabled="creating" @click="createMonth">
            {{ creating ? '拉取数据中…' : '创建' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { retrospectiveApi } from '../api'
import { useAuthStore } from '../stores/auth'
import { message } from '../utils/message'

const auth = useAuthStore()
const summaries = ref([])
const currentMonth = ref('')
const detail = ref(null)
const loading = ref(false)
const editing = ref(false)
const editingTodos = ref(false)
const editingProblems = ref(false)
const saving = ref(false)
const savingTodos = ref(false)
const savingProblems = ref(false)
const createVisible = ref(false)
const creating = ref(false)

const DEFAULT_ONLINE_ISSUES_URL =
  'https://doc.weixin.qq.com/sheet/e3_AS8A-QZEAGcCNH2Xkdb5YQe6rWStb?scode=AGsAnweJAA03valOnXAS8A-QZEAGc&tab=BB08J2'

const emptyRow = () => ({
  project_name: '',
  online_time: '',
  participants: '',
  bug_count: '',
  status: '',
})

const form = reactive({
  title: '',
  scale_sheet_url: '',
  online_issues_url: '',
  scale_completed: [],
  scale_planned: [],
  problems: [],
  todos: [],
})

const todoDraft = ref([])
const problemDraft = ref([])

const createForm = reactive({
  year_month: '',
  title: '',
})

const monthOptions = computed(() => summaries.value)

const currentIndex = computed(() =>
  summaries.value.findIndex((m) => m.year_month === currentMonth.value)
)

const prevMonth = computed(() => {
  const idx = currentIndex.value
  return idx >= 0 && idx < summaries.value.length - 1
    ? summaries.value[idx + 1].year_month
    : ''
})

const nextMonth = computed(() => {
  const idx = currentIndex.value
  return idx > 0 ? summaries.value[idx - 1].year_month : ''
})

const suggestedTitle = computed(() => {
  if (!createForm.year_month) return '例如 202606复盘会'
  return `${createForm.year_month.replace('-', '')}复盘会`
})

const todosEditable = computed(() => editingTodos.value || editing.value)

const problemsEditable = computed(() => editingProblems.value || editing.value)

const displayTodos = computed(() => {
  if (editingTodos.value) return todoDraft.value
  if (editing.value) return form.todos
  return detail.value?.todos || []
})

const displayProblems = computed(() => {
  if (editingProblems.value) return problemDraft.value
  if (editing.value) return form.problems
  return detail.value?.problems || []
})

function formatMonthLabel(ym) {
  const [y, m] = ym.split('-')
  return `${y}年${Number(m)}月复盘`
}

function cloneDetail(data) {
  form.title = data.title
  form.scale_sheet_url = data.scale_sheet_url
  form.online_issues_url = data.online_issues_url
  form.scale_completed = data.scale_completed.map((r) => ({ ...r }))
  form.scale_planned = data.scale_planned.map((r) => ({ ...r }))
  form.problems = [...data.problems]
  form.todos = [...data.todos]
}

async function loadSummaries() {
  const { data } = await retrospectiveApi.list()
  summaries.value = data
  if (!currentMonth.value && data.length) {
    currentMonth.value = data[0].year_month
  }
}

async function loadDetail() {
  if (!currentMonth.value) {
    detail.value = null
    return
  }
  loading.value = true
  editing.value = false
  editingTodos.value = false
  editingProblems.value = false
  try {
    const { data } = await retrospectiveApi.get(currentMonth.value)
    detail.value = data
  } catch {
    detail.value = null
  } finally {
    loading.value = false
  }
}

function switchMonth(ym) {
  currentMonth.value = ym
  loadDetail()
}

function openEdit() {
  if (editing.value) {
    editing.value = false
    return
  }
  if (detail.value) {
    editingTodos.value = false
    editingProblems.value = false
    cloneDetail(detail.value)
    editing.value = true
  }
}

function startProblemsEdit() {
  if (!detail.value) return
  editing.value = false
  editingTodos.value = false
  problemDraft.value = [...detail.value.problems]
  if (!problemDraft.value.length) {
    problemDraft.value.push('')
  }
  editingProblems.value = true
}

function cancelProblemsEdit() {
  editingProblems.value = false
  problemDraft.value = []
}

function addProblemItem() {
  if (editingProblems.value) {
    problemDraft.value.push('')
    return
  }
  addListItem('problems')
}

function removeProblemItem(idx) {
  if (editingProblems.value) {
    problemDraft.value.splice(idx, 1)
    return
  }
  removeListItem('problems', idx)
}

async function saveProblems() {
  savingProblems.value = true
  try {
    const problems = problemDraft.value.map((s) => s.trim()).filter(Boolean)
    const { data } = await retrospectiveApi.updateProblems(currentMonth.value, problems)
    detail.value = data
    editingProblems.value = false
    problemDraft.value = []
    message.success('问题记录已保存')
  } finally {
    savingProblems.value = false
  }
}

function startTodosEdit() {
  if (!detail.value) return
  editing.value = false
  editingProblems.value = false
  todoDraft.value = [...detail.value.todos]
  if (!todoDraft.value.length) {
    todoDraft.value.push('')
  }
  editingTodos.value = true
}

function cancelTodosEdit() {
  editingTodos.value = false
  todoDraft.value = []
}

function addTodoItem() {
  if (editingTodos.value) {
    todoDraft.value.push('')
    return
  }
  addListItem('todos')
}

function removeTodoItem(idx) {
  if (editingTodos.value) {
    todoDraft.value.splice(idx, 1)
    return
  }
  removeListItem('todos', idx)
}

async function saveTodos() {
  savingTodos.value = true
  try {
    const todos = todoDraft.value.map((s) => s.trim()).filter(Boolean)
    const { data } = await retrospectiveApi.updateTodos(currentMonth.value, todos)
    detail.value = data
    editingTodos.value = false
    todoDraft.value = []
    message.success('TODO 已保存')
  } finally {
    savingTodos.value = false
  }
}

function addRow(field) {
  form[field].push(emptyRow())
}

function removeRow(field, idx) {
  form[field].splice(idx, 1)
}

function addListItem(field) {
  form[field].push('')
}

function removeListItem(field, idx) {
  form[field].splice(idx, 1)
}

async function save() {
  saving.value = true
  try {
    const payload = {
      title: form.title,
      scale_sheet_url: form.scale_sheet_url,
      online_issues_url: form.online_issues_url,
      scale_completed: form.scale_completed.filter((r) => r.project_name.trim()),
      scale_planned: form.scale_planned.filter((r) => r.project_name.trim()),
      problems: form.problems.filter((s) => s.trim()),
      todos: form.todos.filter((s) => s.trim()),
    }
    const { data } = await retrospectiveApi.update(currentMonth.value, payload)
    detail.value = data
    editing.value = false
    await loadSummaries()
    message.success('已保存')
  } finally {
    saving.value = false
  }
}

function openCreate() {
  const now = new Date()
  createForm.year_month = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
  createForm.title = ''
  createVisible.value = true
}

async function createMonth() {
  if (!createForm.year_month) {
    message.error('请选择月份')
    return
  }
  creating.value = true
  try {
    const title = createForm.title.trim() || suggestedTitle.value
    const { data } = await retrospectiveApi.create({
      year_month: createForm.year_month,
      title,
      online_issues_url: DEFAULT_ONLINE_ISSUES_URL,
      scale_completed: [],
      scale_planned: [],
      problems: [],
      todos: [],
    })
    createVisible.value = false
    await loadSummaries()
    currentMonth.value = data.year_month
    await loadDetail()
    message.success(
      `已创建：规模表 ${data.scale_completed.length} 条、规划表 ${data.scale_planned.length} 条，可点击「编辑」调整`
    )
  } finally {
    creating.value = false
  }
}

onMounted(async () => {
  await loadSummaries()
  await loadDetail()
})
</script>

<style scoped>
.retro-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.retro-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  flex-wrap: wrap;
}

.toolbar-left,
.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.month-select {
  min-width: 180px;
}

.retro-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
  padding: 12px 18px;
}

.retro-nav a {
  color: var(--primary);
  text-decoration: none;
  font-size: 14px;
}

.retro-nav a:hover {
  text-decoration: underline;
}

.retro-section {
  padding: 20px 22px;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.section-head h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.section-hint {
  margin: 4px 0 0;
  font-size: 13px;
  color: var(--muted);
}

.section-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.sub-title {
  margin: 20px 0 10px;
  font-size: 15px;
  font-weight: 600;
  color: var(--text-secondary, #606266);
}

.sub-title:first-of-type {
  margin-top: 0;
}

.ext-link {
  font-size: 13px;
  color: var(--primary);
  text-decoration: none;
  white-space: nowrap;
}

.ext-link:hover {
  text-decoration: underline;
}

.retro-table .cell-input {
  width: 100%;
  min-width: 0;
  font-size: 13px;
}

.add-row-btn {
  margin-top: 8px;
}

.retro-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.list-item {
  margin-bottom: 10px;
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.list-index {
  flex-shrink: 0;
  min-width: 1.8em;
  font-weight: 600;
  color: var(--text-secondary, #606266);
  line-height: 1.6;
}

.list-text {
  flex: 1;
  line-height: 1.6;
}

.list-input {
  flex: 1;
}

.inline-link {
  margin-bottom: 16px;
}

.inline-link label {
  display: block;
  margin-bottom: 6px;
  font-size: 13px;
  color: var(--muted);
}

.retro-loading,
.retro-empty {
  padding: 48px;
  text-align: center;
  color: var(--muted);
}

.retro-empty p {
  margin-bottom: 16px;
}

.muted {
  color: var(--muted);
  font-size: 14px;
  margin: 0;
}

.create-hint {
  margin: 12px 0 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--muted);
}
</style>
