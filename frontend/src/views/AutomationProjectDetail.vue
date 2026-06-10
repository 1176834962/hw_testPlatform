<template>
  <div class="auto-page">
    <router-link to="/automation?tab=projects" class="auto-back">← 返回项目列表</router-link>

    <div class="auto-detail-top">
      <div class="title-block">
        <h2>{{ project?.name || '加载中…' }}</h2>
        <p>{{ project?.description || '编排跨端自动化步骤，可引用多个定位集' }}</p>
        <div v-if="steps.length" class="auto-meta-row">
          <span class="auto-meta-chip">共 {{ steps.length }} 步</span>
        </div>
      </div>
      <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreateStep">+ 添加步骤</button>
    </div>

    <div class="auto-section">
      <div class="auto-section-head">
        <h3>步骤列表</h3>
        <p>拖拽左侧手柄调整顺序；支持定位操作、切 App、等待与断言</p>
      </div>
      <div class="auto-section-body loading-overlay" :class="{ 'is-loading': loading || reorderSaving }">
        <div v-if="steps.length" class="auto-step-table" :class="{ 'has-actions': auth.canEdit, 'has-drag': auth.canEdit }">
          <div class="auto-step-row auto-step-head">
            <span v-if="auth.canEdit" class="auto-step-col auto-step-col-drag" />
            <span class="auto-step-col auto-step-col-index">序号</span>
            <span class="auto-step-col auto-step-col-type">类型</span>
            <span class="auto-step-col auto-step-col-desc">步骤说明</span>
            <span v-if="auth.canEdit" class="auto-step-col auto-step-col-actions">操作</span>
          </div>
          <div
            v-for="(row, index) in steps"
            :key="row.id"
            class="auto-step-row auto-step-item"
            :class="rowClass(index)"
            :draggable="auth.canEdit"
            @dragstart="onDragStart(index)"
            @dragend="onDragEnd"
            @dragover="onDragOver($event, index)"
            @dragleave="onDragLeave"
            @drop="onDrop(index)"
          >
            <span v-if="auth.canEdit" class="auto-step-col auto-step-col-drag">
              <span class="drag-handle" title="拖拽排序">⋮⋮</span>
            </span>
            <span class="auto-step-col auto-step-col-index">
              <span class="auto-step-index">{{ index + 1 }}</span>
            </span>
            <span class="auto-step-col auto-step-col-type">
              <span class="auto-type-tag" :class="stepTypeTagClass(row.step_type)">
                {{ stepTypeLabel(row.step_type) }}
              </span>
            </span>
            <p class="auto-step-col auto-step-col-desc auto-step-desc">{{ summarizeStep(row) }}</p>
            <div v-if="auth.canEdit" class="auto-step-col auto-step-col-actions auto-actions">
              <button class="btn-link" @click="openEditStep(row)">编辑</button>
              <span class="auto-actions-divider" />
              <button class="btn-link danger" @click="confirmDeleteStep(row.id)">删除</button>
            </div>
          </div>
        </div>
        <div v-else-if="!loading" class="auto-empty">
          <p class="auto-empty-title">还没有步骤</p>
          <p class="auto-empty-desc">点击右上角「添加步骤」，可引用多个定位集里的定位项</p>
        </div>
      </div>
    </div>

    <div v-if="stepModalVisible" class="modal-mask" @click.self="stepModalVisible = false">
      <div class="modal modal-wide">
        <div class="modal-header">
          <span>{{ stepEditing ? '编辑步骤' : '添加步骤' }}</span>
          <button class="btn-link" @click="stepModalVisible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>步骤类型 *</label>
            <select v-model="stepForm.step_type" class="select" @change="onStepTypeChange">
              <option v-for="o in meta.step_types" :key="o.value" :value="o.value">{{ o.label }}</option>
            </select>
          </div>

          <div v-if="stepForm.step_type === 'use_locator'" class="form-row">
            <label>选择定位 *</label>
            <div class="locator-cascade">
              <select v-model="selectedSheetId" class="select" @change="onSheetChange">
                <option :value="null">请选择定位集</option>
                <option v-for="s in locatorSheets" :key="s.id" :value="s.id">
                  {{ s.name }}
                </option>
              </select>
              <select
                v-model="stepForm.locator_entry_id"
                class="select"
                :disabled="!selectedSheetId || sheetEntriesLoading"
                @change="onLocatorPick"
              >
                <option :value="null">
                  {{ sheetEntriesLoading ? '加载中…' : '请选择定位名称' }}
                </option>
                <option v-for="e in sheetEntriesWithTemplate" :key="e.id" :value="e.id">
                  {{ e.name }} · {{ platformLabel(e.platform) }}
                </option>
              </select>
            </div>
            <p
              v-if="selectedSheetId && !sheetEntriesLoading && !sheetEntriesWithTemplate.length"
              class="warn-hint"
            >
              该定位集暂无已截取图像模板的定位项
            </p>
          </div>

          <template v-if="stepForm.step_type === 'use_locator'">
            <div class="form-row">
              <label>操作 *</label>
              <select v-model="stepForm.action" class="select">
                <option v-for="o in meta.actions" :key="o.value" :value="o.value">{{ o.label }}</option>
              </select>
            </div>
            <div v-if="stepForm.action === 'input'" class="form-row">
              <label>输入内容 *</label>
              <input v-model="stepForm.params.text" class="input" placeholder="要输入的文本" />
            </div>
            <div v-if="stepForm.action === 'swipe'" class="form-row">
              <label>滑动方向 *</label>
              <select v-model="stepForm.params.direction" class="select">
                <option v-for="o in meta.swipe_directions" :key="o.value" :value="o.value">
                  {{ o.label }}
                </option>
              </select>
            </div>
          </template>

          <template v-else-if="stepForm.step_type === 'open_app'">
            <div class="form-row">
              <label>App *</label>
              <select v-model="stepForm.params.app_key" class="select">
                <option v-for="o in meta.app_presets" :key="o.value" :value="o.value">{{ o.label }}</option>
              </select>
            </div>
          </template>

          <template v-else-if="stepForm.step_type === 'wait'">
            <div class="form-row">
              <label>等待秒数 *</label>
              <input v-model.number="stepForm.params.seconds" type="number" min="0.1" step="0.5" class="input" />
            </div>
          </template>

          <template v-else-if="stepForm.step_type === 'assert'">
            <div class="form-row">
              <label>选择定位 *</label>
              <div class="locator-cascade">
                <select v-model="selectedSheetId" class="select" @change="onSheetChange">
                  <option :value="null">请选择定位集</option>
                  <option v-for="s in locatorSheets" :key="s.id" :value="s.id">
                    {{ s.name }}
                  </option>
                </select>
                <select
                  v-model="stepForm.locator_entry_id"
                  class="select"
                  :disabled="!selectedSheetId || sheetEntriesLoading"
                >
                  <option :value="null">
                    {{ sheetEntriesLoading ? '加载中…' : '请选择定位名称' }}
                  </option>
                  <option v-for="e in sheetEntriesWithTemplate" :key="e.id" :value="e.id">
                    {{ e.name }} · {{ platformLabel(e.platform) }}
                  </option>
                </select>
              </div>
              <p class="muted" style="margin: 8px 0 0">断言当前画面包含该定位的图像模板</p>
              <p
                v-if="selectedSheetId && !sheetEntriesLoading && !sheetEntriesWithTemplate.length"
                class="warn-hint"
              >
                该定位集暂无已截取图像模板的定位项
              </p>
            </div>
          </template>

        </div>
        <div class="modal-footer">
          <button class="btn" @click="stepModalVisible = false">取消</button>
          <button class="btn btn-primary" :disabled="stepSaving" @click="saveStep">
            {{ stepSaving ? '保存中…' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { automationApi } from '../api'
import { useDragReorder } from '../composables/useDragReorder'
import { useAuthStore } from '../stores/auth'
import { message } from '../utils/message'
import {
  PLATFORM_LABELS,
  STEP_TYPE_LABELS,
  summarizeStep,
} from '../constants/automation'

const DEFAULT_ACTION_BY_ELEMENT = {
  button: 'click',
  input: 'input',
  text: 'click',
  list_item: 'click',
  image: 'click',
  other: 'click',
}

const auth = useAuthStore()
const route = useRoute()
const projectId = computed(() => Number(route.params.id))

const project = ref(null)
const steps = ref([])
const loading = ref(false)
const meta = ref({
  step_types: [],
  actions: [],
  swipe_directions: [],
  app_presets: [],
})

const stepModalVisible = ref(false)
const stepEditing = ref(false)
const stepSaving = ref(false)
const reorderSaving = ref(false)
let stepEditId = null

const locatorSheets = ref([])
const selectedSheetId = ref(null)
const sheetEntries = ref([])
const sheetEntriesLoading = ref(false)

const stepForm = reactive({
  step_type: 'use_locator',
  locator_entry_id: null,
  action: 'click',
  params: {
    text: '',
    direction: 'up',
    app_key: 'cloud_app',
    seconds: 2,
  },
  remark: '',
})

const selectedLocator = computed(() =>
  sheetEntries.value.find((x) => x.id === stepForm.locator_entry_id)
)

const sheetEntriesWithTemplate = computed(() =>
  sheetEntries.value.filter((e) => e.template_image)
)

async function persistStepOrder(orderedSteps) {
  reorderSaving.value = true
  try {
    steps.value = orderedSteps
    await automationApi.reorderProjectSteps(
      projectId.value,
      orderedSteps.map((s) => s.id)
    )
  } catch (err) {
    message.error(err.message || '排序保存失败')
    await loadProject()
  } finally {
    reorderSaving.value = false
  }
}

const { onDragStart, onDragEnd, onDragOver, onDragLeave, onDrop, rowClass } = useDragReorder(
  () => steps.value,
  persistStepOrder
)

function stepTypeLabel(value) {
  return STEP_TYPE_LABELS[value] || value
}

function stepTypeTagClass(type) {
  if (type === 'assert') return 'assert'
  if (type === 'wait') return 'wait'
  if (type === 'open_app') return 'app'
  return ''
}

function platformLabel(value) {
  return PLATFORM_LABELS[value] || value
}

async function loadMeta() {
  const { data } = await automationApi.getMeta()
  meta.value = data
}

async function loadProject() {
  loading.value = true
  try {
    const { data } = await automationApi.getProject(projectId.value)
    project.value = data
    steps.value = data.steps || []
  } finally {
    loading.value = false
  }
}

async function loadLocatorSheets() {
  const { data } = await automationApi.listLocatorSheets('')
  locatorSheets.value = data
}

async function loadSheetEntries(sheetId) {
  if (!sheetId) {
    sheetEntries.value = []
    return
  }
  sheetEntriesLoading.value = true
  try {
    const { data } = await automationApi.getLocatorSheet(sheetId)
    sheetEntries.value = data.entries || []
  } finally {
    sheetEntriesLoading.value = false
  }
}

function onSheetChange() {
  stepForm.locator_entry_id = null
  loadSheetEntries(selectedSheetId.value)
}

function resetLocatorCascade() {
  selectedSheetId.value = null
  sheetEntries.value = []
}

async function setupLocatorCascadeFromRow(row) {
  resetLocatorCascade()
  if (!row.locator_entry_id) return
  await loadLocatorSheets()
  let sheet = locatorSheets.value.find((s) => s.name === row.locator_sheet_name)
  if (!sheet) {
    const { data } = await automationApi.listLocatorEntries({ keyword: row.locator_name || '' })
    const match = data.find((e) => e.id === row.locator_entry_id)
    if (match) {
      sheet = locatorSheets.value.find((s) => s.name === match.sheet_name)
    }
  }
  if (sheet) {
    selectedSheetId.value = sheet.id
    await loadSheetEntries(sheet.id)
  }
}

function resetStepForm() {
  stepForm.step_type = 'use_locator'
  stepForm.locator_entry_id = null
  stepForm.action = 'click'
  stepForm.params.text = ''
  stepForm.params.direction = 'up'
  stepForm.params.app_key = 'cloud_app'
  stepForm.params.seconds = 2
  stepForm.remark = ''
  resetLocatorCascade()
}

function onStepTypeChange() {
  resetLocatorCascade()
  stepForm.locator_entry_id = null
  if (['use_locator', 'assert'].includes(stepForm.step_type) && !locatorSheets.value.length) {
    loadLocatorSheets()
  }
}

function onLocatorPick() {
  const item = selectedLocator.value
  if (!item) return
  stepForm.action = DEFAULT_ACTION_BY_ELEMENT[item.element_type] || 'click'
}

function buildParamsJson() {
  if (stepForm.step_type === 'use_locator') {
    if (stepForm.action === 'input') return JSON.stringify({ text: stepForm.params.text })
    if (stepForm.action === 'swipe') return JSON.stringify({ direction: stepForm.params.direction })
    return '{}'
  }
  if (stepForm.step_type === 'open_app') {
    return JSON.stringify({ app_key: stepForm.params.app_key })
  }
  if (stepForm.step_type === 'wait') {
    return JSON.stringify({ seconds: stepForm.params.seconds })
  }
  if (stepForm.step_type === 'assert') {
    return '{}'
  }
  return '{}'
}

function fillStepFormFromRow(row) {
  stepForm.step_type = row.step_type
  stepForm.locator_entry_id = row.locator_entry_id
  stepForm.action = row.action || 'click'
  stepForm.remark = row.remark || ''
  let params = {}
  try {
    params = JSON.parse(row.params_json || '{}')
  } catch {
    params = {}
  }
  stepForm.params.text = params.text || ''
  stepForm.params.direction = params.direction || 'up'
  stepForm.params.app_key = params.app_key || 'cloud_app'
  stepForm.params.seconds = params.seconds ?? 2
}

async function openCreateStep() {
  stepEditing.value = false
  stepEditId = null
  resetStepForm()
  await loadLocatorSheets()
  stepModalVisible.value = true
}

async function openEditStep(row) {
  stepEditing.value = true
  stepEditId = row.id
  fillStepFormFromRow(row)
  if (['assert', 'use_locator'].includes(row.step_type)) {
    await setupLocatorCascadeFromRow(row)
  } else {
    resetLocatorCascade()
  }
  stepModalVisible.value = true
}

async function saveStep() {
  if (stepForm.step_type === 'use_locator' && !stepForm.locator_entry_id) {
    message.error('请选择定位集和定位名称')
    return
  }
  if (stepForm.step_type === 'use_locator' && stepForm.action === 'input' && !stepForm.params.text.trim()) {
    message.error('请填写输入内容')
    return
  }
  if (stepForm.step_type === 'wait' && !(stepForm.params.seconds > 0)) {
    message.error('等待秒数需大于 0')
    return
  }
  if (stepForm.step_type === 'assert' && !stepForm.locator_entry_id) {
    message.error('请选择定位集和定位名称')
    return
  }

  const needsLocator =
    stepForm.step_type === 'use_locator' || stepForm.step_type === 'assert'

  const payload = {
    step_type: stepForm.step_type,
    locator_entry_id: needsLocator ? stepForm.locator_entry_id : null,
    action: stepForm.step_type === 'use_locator' ? stepForm.action : '',
    params_json: buildParamsJson(),
    remark: stepForm.remark,
  }

  stepSaving.value = true
  try {
    if (stepEditing.value && stepEditId) {
      await automationApi.updateProjectStep(projectId.value, stepEditId, payload)
      message.success('已更新')
    } else {
      await automationApi.createProjectStep(projectId.value, payload)
      message.success('已添加步骤')
    }
    stepModalVisible.value = false
    await loadProject()
  } finally {
    stepSaving.value = false
  }
}

async function confirmDeleteStep(id) {
  if (!window.confirm('确定删除该步骤？')) return
  await automationApi.removeProjectStep(projectId.value, id)
  message.success('已删除')
  await loadProject()
}

onMounted(async () => {
  await loadMeta()
  await loadProject()
})
</script>

<style scoped>
.muted {
  color: var(--text-secondary);
  font-size: 13px;
}

.modal-wide {
  width: min(560px, 92vw);
}

.locator-cascade {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

@media (max-width: 520px) {
  .locator-cascade {
    grid-template-columns: 1fr;
  }
}

.locator-preview {
  margin: 8px 0 0;
  word-break: break-all;
  font-family: ui-monospace, monospace;
  font-size: 12px;
}

.warn-hint {
  margin: 8px 0 0;
  color: #b45309;
  font-size: 13px;
}
</style>
