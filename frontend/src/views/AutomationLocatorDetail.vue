<template>
  <div class="auto-page">
    <LocatorAgentBar />

    <router-link to="/automation?tab=locators" class="auto-back">← 返回定位列表</router-link>

    <div class="auto-detail-top">
      <div class="title-block">
        <h2>{{ sheet?.name || '加载中…' }}</h2>
        <p>{{ sheet?.description || '通过图像模板定位，灰度匹配，跨机型适配' }}</p>
        <div v-if="entries.length" class="auto-meta-row">
          <span class="auto-meta-chip">共 {{ entries.length }} 条定位</span>
        </div>
      </div>
      <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreateEntry">+ 新增定位</button>
    </div>

    <div class="auto-section">
      <div class="auto-section-head">
        <h3>定位项</h3>
        <p>拖拽左侧手柄调整顺序；截取目标区域保存为灰度图像模板</p>
      </div>
      <div class="auto-section-body loading-overlay" :class="{ 'is-loading': loading || reorderSaving }">
        <div class="table-wrap" style="margin: 0 22px 22px">
          <table v-if="entries.length || loading" class="data-table" :class="{ 'has-drag': auth.canEdit }">
            <thead>
              <tr>
                <th v-if="auth.canEdit" style="width: 40px" />
                <th style="width: 56px">序号</th>
                <th style="width: 160px">名称</th>
                <th style="width: 110px">所属端</th>
                <th style="width: 120px">模板</th>
                <th v-if="auth.canEdit" style="width: 120px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(row, index) in entries"
                :key="row.id"
                :class="rowClass(index)"
                :draggable="auth.canEdit"
                @dragstart="onDragStart(index)"
                @dragend="onDragEnd"
                @dragover="onDragOver($event, index)"
                @dragleave="onDragLeave"
                @drop="onDrop(index)"
              >
                <td v-if="auth.canEdit">
                  <span class="drag-handle" title="拖拽排序">⋮⋮</span>
                </td>
                <td><span class="auto-num">{{ index + 1 }}</span></td>
                <td><strong>{{ row.name }}</strong></td>
                <td>{{ platformLabel(row.platform) }}</td>
                <td>
                  <button
                    v-if="row.template_image"
                    type="button"
                    class="template-thumb-btn"
                    :title="`查看 ${row.name} 模板`"
                    @click="openPreview(row.template_image, row.name)"
                  >
                    <img
                      :src="toPngDataUrl(row.template_image)"
                      :alt="`${row.name} 模板`"
                      class="template-thumb"
                    />
                  </button>
                  <span v-else class="muted">未截取</span>
                </td>
                <td v-if="auth.canEdit">
                  <div class="auto-actions">
                    <button class="btn-link" @click="openEditEntry(row)">编辑</button>
                    <span class="auto-actions-divider" />
                    <button class="btn-link danger" @click="confirmDeleteEntry(row.id)">删除</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="auto-empty">
            <p class="auto-empty-title">还没有定位项</p>
            <p class="auto-empty-desc">点击右上角新增，并从手机截取图像模板</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="entryModalVisible" class="modal-mask" @click.self="entryModalVisible = false">
      <div class="modal modal-wide">
        <div class="modal-header">
          <span>{{ entryEditing ? '编辑定位' : '新增定位' }}</span>
          <button class="btn-link" @click="entryModalVisible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>名称 *</label>
            <input v-model="entryForm.name" class="input" placeholder="如：登录按钮、退出登录" />
          </div>
          <div class="auto-form-section">
            <p class="auto-form-section-title">从手机截取 *</p>
            <button type="button" class="btn btn-primary" :disabled="picking" @click="askPhoneCapture">
              从手机截取
            </button>
            <div v-if="entryForm.template_image" class="template-preview-wrap">
              <p class="muted template-hint">当前灰度图像模板（点击放大）</p>
              <button
                type="button"
                class="template-preview-btn"
                @click="openPreview(entryForm.template_image, entryForm.name || '模板预览')"
              >
                <img
                  :src="toPngDataUrl(entryForm.template_image)"
                  alt="当前模板"
                  class="template-preview"
                />
              </button>
            </div>
            <p v-else class="muted template-hint">请先截取目标按钮或文字区域</p>
          </div>
          <div class="form-row">
            <label>所属端</label>
            <select v-model="entryForm.platform" class="select">
              <option v-for="o in meta.platforms" :key="o.value" :value="o.value">{{ o.label }}</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="entryModalVisible = false">取消</button>
          <button class="btn btn-primary" :disabled="entrySaving" @click="saveEntry">
            {{ entrySaving ? '保存中…' : '保存' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="pickModalVisible" class="modal-mask pick-mask" @click.self="closePickModal">
      <div class="modal modal-pick">
        <div class="modal-header">
          <span>点击截图上的目标区域</span>
          <button class="btn-link" @click="closePickModal">×</button>
        </div>
        <div class="modal-body pick-body">
          <p v-if="pickLoading" class="muted">正在截取手机当前页面…</p>
          <p v-else-if="pickHint" class="pick-hint">{{ pickHint }}</p>
          <div v-if="screenshotUrl" class="shot-box">
            <img
              ref="shotImgRef"
              :src="screenshotUrl"
              alt="手机截图"
              class="shot-img"
              @click="onShotClick"
            />
          </div>
        </div>
      </div>
    </div>

    <div v-if="previewVisible" class="modal-mask preview-mask" @click.self="closePreview">
      <div class="modal modal-preview">
        <div class="modal-header">
          <span>{{ previewTitle }}</span>
          <button class="btn-link" @click="closePreview">×</button>
        </div>
        <div class="modal-body preview-body">
          <img :src="previewUrl" :alt="previewTitle" class="preview-img" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import LocatorAgentBar from '../components/LocatorAgentBar.vue'
import { automationApi, locatorAgentApi } from '../api'
import { PLATFORM_LABELS } from '../constants/automation'
import { useDragReorder } from '../composables/useDragReorder'
import { useAuthStore } from '../stores/auth'
import { message } from '../utils/message'
import { toPngDataUrl } from '../utils/templateImage'

const auth = useAuthStore()
const route = useRoute()
const sheetId = computed(() => Number(route.params.id))

const sheet = ref(null)
const entries = ref([])
const loading = ref(false)
const reorderSaving = ref(false)
const meta = ref({ platforms: [] })

const entryModalVisible = ref(false)
const entryEditing = ref(false)
const entrySaving = ref(false)
let entryEditId = null

const entryForm = reactive({
  name: '',
  locator: '',
  element_type: 'image',
  platform: 'other',
  template_image: '',
})

const pickModalVisible = ref(false)
const pickLoading = ref(false)
const picking = ref(false)
const pickHint = ref('')
const screenshotUrl = ref('')
const shotImageBase64 = ref('')
const shotSize = ref({ width: 0, height: 0 })
const shotImgRef = ref(null)

const previewVisible = ref(false)
const previewUrl = ref('')
const previewTitle = ref('')

function openPreview(base64, title = '模板预览') {
  const url = toPngDataUrl(base64)
  if (!url) return
  previewUrl.value = url
  previewTitle.value = title || '模板预览'
  previewVisible.value = true
}

function closePreview() {
  previewVisible.value = false
  previewUrl.value = ''
  previewTitle.value = ''
}

function platformLabel(value) {
  return PLATFORM_LABELS[value] || value || '—'
}

async function loadMeta() {
  const { data } = await automationApi.getMeta()
  meta.value = data
}

async function loadSheet() {
  loading.value = true
  try {
    const { data } = await automationApi.getLocatorSheet(sheetId.value)
    sheet.value = data
    entries.value = data.entries || []
  } finally {
    loading.value = false
  }
}

async function persistEntryOrder(orderedEntries) {
  reorderSaving.value = true
  try {
    entries.value = orderedEntries
    await automationApi.reorderLocatorEntries(
      sheetId.value,
      orderedEntries.map((e) => e.id)
    )
  } catch (err) {
    message.error(err.message || '排序保存失败')
    await loadSheet()
  } finally {
    reorderSaving.value = false
  }
}

const { onDragStart, onDragEnd, onDragOver, onDragLeave, onDrop, rowClass } = useDragReorder(
  () => entries.value,
  persistEntryOrder
)

function resetEntryForm() {
  entryForm.name = ''
  entryForm.locator = ''
  entryForm.element_type = 'image'
  entryForm.platform = 'other'
  entryForm.template_image = ''
}

function openCreateEntry() {
  entryEditing.value = false
  entryEditId = null
  resetEntryForm()
  entryModalVisible.value = true
}

function openEditEntry(row) {
  entryEditing.value = true
  entryEditId = row.id
  entryForm.name = row.name
  entryForm.locator = row.locator
  entryForm.element_type = row.element_type || 'image'
  entryForm.platform = row.platform || 'other'
  entryForm.template_image = row.template_image || ''
  entryModalVisible.value = true
}

async function saveEntry() {
  if (!entryForm.name.trim()) {
    message.error('请填写名称')
    return
  }
  if (!entryForm.template_image) {
    message.error('请先「从手机截取」并保存图像模板')
    return
  }
  entryForm.locator = `image:${entryForm.name.trim()}`
  entrySaving.value = true
  try {
    const payload = {
      name: entryForm.name.trim(),
      locator: entryForm.locator,
      element_type: 'image',
      platform: entryForm.platform,
      remark: '',
      template_image: entryForm.template_image,
    }
    if (entryEditing.value && entryEditId) {
      await automationApi.updateLocatorEntry(sheetId.value, entryEditId, payload)
      message.success('已更新')
    } else {
      await automationApi.createLocatorEntry(sheetId.value, payload)
      message.success('已新增')
    }
    entryModalVisible.value = false
    await loadSheet()
  } finally {
    entrySaving.value = false
  }
}

async function confirmDeleteEntry(id) {
  if (!window.confirm('确定删除该定位？')) return
  await automationApi.removeLocatorEntry(sheetId.value, id)
  message.success('已删除')
  await loadSheet()
}

async function askPhoneCapture() {
  const ok = window.confirm(
    '是否截取当前 USB 连接的手机页面？\n\n请确保手机已解锁并停留在目标页面，且已启动 locator_agent。'
  )
  if (!ok) return
  picking.value = true
  try {
    const status = await locatorAgentApi.status()
    if (!status.connected) {
      message.error(status.message || '未检测到 USB 设备，请先连接手机并运行 ./locator_agent/start.sh')
      return
    }
    pickModalVisible.value = true
    pickLoading.value = true
    pickHint.value = ''
    const shot = await locatorAgentApi.screenshot()
    if (screenshotUrl.value) URL.revokeObjectURL(screenshotUrl.value)
    const binary = atob(shot.image_base64)
    const bytes = new Uint8Array(binary.length)
    for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i)
    const blob = new Blob([bytes], { type: 'image/png' })
    screenshotUrl.value = URL.createObjectURL(blob)
    shotImageBase64.value = shot.image_base64 || ''
    shotSize.value = { width: shot.width || status.screen_width || 0, height: shot.height || status.screen_height || 0 }
    pickHint.value = `设备 ${shot.serial || status.serial} · 点击目标区域`
  } catch (err) {
    message.error(err.message || '截取失败')
    pickModalVisible.value = false
  } finally {
    pickLoading.value = false
    picking.value = false
  }
}

async function onShotClick(event) {
  const img = shotImgRef.value
  if (!img) return
  const rect = img.getBoundingClientRect()
  const scaleX = img.naturalWidth / rect.width
  const scaleY = img.naturalHeight / rect.height
  const x = Math.round((event.clientX - rect.left) * scaleX)
  const y = Math.round((event.clientY - rect.top) * scaleY)
  try {
    pickHint.value = '正在保存图像模板…'
    const result = await locatorAgentApi.locate(x, y, {
      width: shotSize.value.width || img.naturalWidth,
      height: shotSize.value.height || img.naturalHeight,
      image_base64: shotImageBase64.value,
    })
    if (!result.template_image) {
      pickHint.value = '未能生成图像模板，请重试'
      return
    }
    entryForm.template_image = result.template_image
    if (!entryForm.name.trim()) {
      entryForm.name = '元素'
    }
    message.success('已保存图像模板')
    closePickModal()
  } catch (err) {
    pickHint.value = err.message || '截取失败，请重试'
  }
}

function closePickModal() {
  pickModalVisible.value = false
  if (screenshotUrl.value) {
    URL.revokeObjectURL(screenshotUrl.value)
    screenshotUrl.value = ''
  }
  shotImageBase64.value = ''
}

onMounted(async () => {
  await loadMeta()
  await loadSheet()
})
</script>

<style scoped>
.muted {
  color: var(--text-secondary);
  font-size: 13px;
}

.modal-wide {
  width: min(480px, 92vw);
}

.modal-pick {
  width: min(420px, 92vw);
}

.template-hint {
  margin: 8px 0 0;
  font-size: 13px;
}

.pick-body {
  min-height: 120px;
}

.pick-hint {
  margin: 0 0 8px;
  color: var(--text-secondary);
  font-size: 13px;
}

.shot-box {
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
  max-height: 70vh;
  overflow-y: auto;
}

.shot-img {
  display: block;
  width: 100%;
  cursor: crosshair;
}

.pick-mask {
  z-index: 1200;
}

.preview-mask {
  z-index: 1300;
}

.modal-preview {
  width: min(520px, 92vw);
}

.preview-body {
  display: flex;
  justify-content: center;
  padding: 16px 22px 22px;
  background: var(--bg-secondary, #f5f5f5);
}

.preview-img {
  display: block;
  max-width: 100%;
  max-height: 70vh;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: #fff;
  image-rendering: pixelated;
}

.template-thumb-btn,
.template-preview-btn {
  padding: 0;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  cursor: zoom-in;
  overflow: hidden;
  line-height: 0;
}

.template-thumb-btn:hover,
.template-preview-btn:hover {
  border-color: var(--primary, #1677ff);
}

.template-thumb {
  display: block;
  width: 56px;
  height: 56px;
  object-fit: contain;
  background: repeating-conic-gradient(#e8e8e8 0% 25%, #fff 0% 50%) 50% / 12px 12px;
  image-rendering: pixelated;
}

.template-preview-wrap {
  margin-top: 10px;
}

.template-preview {
  display: block;
  width: 120px;
  height: 120px;
  object-fit: contain;
  background: repeating-conic-gradient(#e8e8e8 0% 25%, #fff 0% 50%) 50% / 16px 16px;
  image-rendering: pixelated;
}
</style>
