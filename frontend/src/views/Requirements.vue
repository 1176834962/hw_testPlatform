<template>
  <div class="page">
    <div class="card">
      <div class="toolbar">
        <div class="toolbar-left">
          <input
            v-model="keyword"
            class="input"
            style="width: 220px"
            placeholder="搜索需求名称"
            @keyup.enter="load"
          />
          <select v-model="testerFilter" class="select" style="width: 140px" @change="load">
            <option value="">全部测试人员</option>
            <option v-for="t in testers" :key="t.id" :value="t.label">{{ t.label }}</option>
          </select>
          <button class="btn" @click="load">搜索</button>
        </div>
        <div class="toolbar-left" style="margin-left: auto">
          <RequirementColumnSettings
            :open="panelOpen"
            :configurable="configurableColumns"
            :show-actions="auth.canEdit"
            @open="openPanel"
            @close="closePanel"
            @toggle-column="toggleColumn"
            @apply="onApplyColumns"
            @reset-draft="resetDraft"
          />
          <router-link v-if="auth.isAdmin" to="/statuses" class="btn btn-ghost">进度配置</router-link>
          <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreate">+ 新增需求</button>
        </div>
      </div>

      <div class="table-wrap loading-overlay" :class="{ 'is-loading': loading }">
        <table class="data-table">
          <thead>
            <tr>
              <th v-for="col in visibleColumns" :key="col.id">{{ col.label }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in list" :key="row.id">
              <td v-for="col in visibleColumns" :key="col.id">
                <template v-if="col.id === 'name'">
                  <div class="name-cell">
                    <a
                      v-if="row.zentao_url"
                      :href="row.zentao_url"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="zentao-name-link"
                      :title="`打开禅道迭代 ${row.iteration_code || ''}`"
                    >{{ row.name }}</a>
                    <span v-else>{{ row.name }}</span>
                  </div>
                </template>
                <template v-else-if="col.id === 'progress_status'">
                  <span
                    v-if="row.progress_status_name"
                    class="tag tag-primary"
                    :style="{
                      color: row.progress_status_color,
                      background: row.progress_status_color + '18',
                    }"
                  >
                    {{ row.progress_status_name }}
                  </span>
                  <span v-else class="muted">-</span>
                </template>
                <template v-else-if="col.id === 'testers'">{{ row.testers || '-' }}</template>
                <template v-else-if="col.id === 'round1_review_date'">{{ fmt(row.round1_review_date) }}</template>
                <template v-else-if="col.id === 'round2_review_date'">{{ fmtOptional(row.round2_review_date) }}</template>
                <template v-else-if="col.id === 'case_review_time'">
                  <span :class="timeClass(row.case_review_time)">{{ fmtOptional(row.case_review_time) }}</span>
                </template>
                <template v-else-if="col.id === 'submit_test_time'">
                  <span :class="timeClass(row.submit_test_time)">{{ fmtOptional(row.submit_test_time) }}</span>
                </template>
                <template v-else-if="col.id === 'smoke_pass_time'">{{ fmtOptional(row.smoke_pass_time) }}</template>
                <template v-else-if="col.id === 'test_complete_time'">{{ fmtOptional(row.test_complete_time) }}</template>
                <template v-else-if="col.id === 'online_time'">
                  <span :class="timeClass(row.online_time)">{{ fmtOptional(row.online_time) }}</span>
                </template>
                <template v-else-if="col.id === 'doc_link'">
                  <a v-if="row.doc_link" :href="row.doc_link" target="_blank" rel="noopener">打开</a>
                  <span v-else class="muted">-</span>
                </template>
                <template v-else-if="col.id === 'remark'">
                  <span class="remark-cell" :title="row.remark">{{ row.remark || '-' }}</span>
                </template>
                <template v-else-if="col.id === 'actions'">
                  <button class="btn-link" @click="openEdit(row)">编辑</button>
                  <button class="btn-link danger" @click="confirmDelete(row.id)">删除</button>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="dialogVisible" class="modal-mask" @click.self="dialogVisible = false">
      <div class="modal">
        <div class="modal-header">
          <span>{{ editing ? '编辑需求' : '新增需求' }}</span>
          <button class="btn-link" @click="dialogVisible = false">×</button>
        </div>
        <div class="modal-body">
          <RequirementForm
            ref="formComp"
            :model="current"
            :statuses="statuses"
            :tester-options="testers"
          />
        </div>
        <div class="modal-footer">
          <button class="btn" @click="dialogVisible = false">取消</button>
          <button class="btn btn-primary" :disabled="saving" @click="onSave">
            {{ saving ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { message } from '../utils/message'
import RequirementForm from '../components/RequirementForm.vue'
import RequirementColumnSettings from '../components/RequirementColumnSettings.vue'
import { useRequirementColumns } from '../composables/useRequirementColumns'
import { requirementApi, statusApi, testerApi } from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const list = ref([])
const statuses = ref([])
const testers = ref([])
const loading = ref(false)
const keyword = ref('')
const testerFilter = ref('')
const dialogVisible = ref(false)
const editing = ref(false)
const current = ref(null)
const formComp = ref()
const saving = ref(false)
let editId = null

const includeActions = computed(() => auth.canEdit)
const {
  panelOpen,
  visibleColumns,
  configurableColumns,
  init,
  openPanel,
  closePanel,
  toggleColumn,
  apply,
  resetDraft,
} = useRequirementColumns(includeActions)

function onApplyColumns() {
  apply(auth.user?.username)
  message.success('列设置已保存')
}

function onDocClick(e) {
  if (!panelOpen.value) return
  const el = e.target
  if (el?.closest?.('.col-settings')) return
  closePanel()
}

function fmt(d) {
  return d || '-'
}
function fmtOptional(d) {
  return d || '无'
}
function timeClass(d) {
  return d ? 'important-time' : 'important-time-empty'
}

async function loadStatuses() {
  const { data } = await statusApi.list()
  statuses.value = data
}

async function loadTesters() {
  const { data } = await testerApi.list()
  testers.value = data
}

async function load() {
  loading.value = true
  try {
    const { data } = await requirementApi.list(keyword.value, testerFilter.value)
    list.value = data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editing.value = false
  editId = null
  current.value = null
  dialogVisible.value = true
}

function openEdit(row) {
  editing.value = true
  editId = row.id
  current.value = { ...row }
  dialogVisible.value = true
}

async function onSave() {
  try {
    formComp.value?.validate()
  } catch (e) {
    message.error(e.message)
    return
  }
  saving.value = true
  try {
    const payload = formComp.value.getData()
    if (editing.value) {
      await requirementApi.update(editId, payload)
      message.success('已更新')
    } else {
      await requirementApi.create(payload)
      message.success('已创建')
    }
    dialogVisible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

function confirmDelete(id) {
  if (window.confirm('确认删除该需求？')) onDelete(id)
}

async function onDelete(id) {
  await requirementApi.remove(id)
  message.success('已删除')
  await load()
}

onMounted(async () => {
  if (!auth.user) await auth.fetchMe()
  init(auth.user?.username)
  document.addEventListener('click', onDocClick)
  await loadStatuses()
  await loadTesters()
  await load()
})

onUnmounted(() => {
  document.removeEventListener('click', onDocClick)
})
</script>

<style scoped>
.zentao-name-link {
  color: var(--brand-blue);
  font-weight: 500;
  text-decoration: none;
}
.zentao-name-link:hover {
  text-decoration: underline;
}
.name-cell {
  max-width: 360px;
  line-height: 1.45;
}
.remark-cell {
  display: inline-block;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  vertical-align: bottom;
}
</style>
