<template>
  <div class="auto-page">
    <router-link to="/automation?tab=runs" class="auto-back">← 返回运行记录</router-link>

    <div v-if="run" class="auto-section">
      <div class="auto-run-hero">
        <div class="auto-run-hero-inner">
          <div>
            <h2 style="margin: 0 0 6px; font-size: 20px; font-weight: 700">
              运行 #{{ run.id }}
            </h2>
            <p style="margin: 0; font-size: 14px; color: var(--text-secondary)">
              {{ run.project_name }}
            </p>
          </div>
          <span class="auto-status" :class="`auto-status-${run.status}`">
            {{ statusLabel(run.status) }}
          </span>
        </div>
      </div>
      <div class="auto-info-grid">
        <div class="auto-info-item">
          <span class="auto-info-label">开始时间</span>
          <span class="auto-info-value">{{ formatDateTime(run.started_at) }}</span>
        </div>
        <div class="auto-info-item">
          <span class="auto-info-label">结束时间</span>
          <span class="auto-info-value">{{ run.finished_at ? formatDateTime(run.finished_at) : '—' }}</span>
        </div>
        <div class="auto-info-item">
          <span class="auto-info-label">操作人</span>
          <span class="auto-info-value">{{ run.created_by || '—' }}</span>
        </div>
        <div class="auto-info-item">
          <span class="auto-info-label">步骤数</span>
          <span class="auto-info-value">{{ stepsSnapshot.length }} 步</span>
        </div>
        <div class="auto-info-item wide">
          <span class="auto-info-label">结果说明</span>
          <span class="auto-info-value">{{ run.result_message || '—' }}</span>
        </div>
        <div v-if="run.remark" class="auto-info-item wide">
          <span class="auto-info-label">备注</span>
          <span class="auto-info-value">{{ run.remark }}</span>
        </div>
      </div>
    </div>

    <div v-if="failureScreenshotUrl" class="auto-section">
      <div class="auto-section-head">
        <h3>失败截图</h3>
        <p>第 {{ run.failure_step_index }} 步失败时的手机页面（点击放大）</p>
      </div>
      <div class="auto-section-body">
        <button type="button" class="failure-shot-btn" @click="openPreview(failureScreenshotUrl, '失败截图')">
          <div class="failure-shot-box">
            <img :src="failureScreenshotUrl" alt="失败截图" class="failure-shot-img" />
          </div>
        </button>
        <p v-if="run.result_message" class="failure-shot-caption">{{ run.result_message }}</p>
      </div>
    </div>

    <div class="auto-section">
      <div class="auto-section-head">
        <h3>步骤快照</h3>
        <p>运行当时的步骤配置</p>
      </div>
      <div class="auto-section-body loading-overlay" :class="{ 'is-loading': loading }">
        <div v-if="stepsSnapshot.length" class="auto-step-table">
          <div class="auto-step-row auto-step-head has-template">
            <span class="auto-step-col auto-step-col-index">序号</span>
            <span class="auto-step-col auto-step-col-type">类型</span>
            <span class="auto-step-col auto-step-col-template">模板</span>
            <span class="auto-step-col auto-step-col-desc">步骤说明</span>
          </div>
          <div
            v-for="(row, index) in stepsSnapshot"
            :key="row.id || index"
            class="auto-step-row auto-step-item has-template"
          >
            <span class="auto-step-col auto-step-col-index">
              <span class="auto-step-index">{{ index + 1 }}</span>
            </span>
            <span class="auto-step-col auto-step-col-type">
              <span class="auto-type-tag" :class="stepTypeTagClass(row.step_type)">
                {{ stepTypeLabel(row.step_type) }}
              </span>
            </span>
            <span class="auto-step-col auto-step-col-template">
              <button
                v-if="row.locator_template_image"
                type="button"
                class="template-thumb-btn"
                :title="`查看 ${row.locator_name || '模板'}`"
                @click="openPreview(row.locator_template_image, row.locator_name || '步骤模板')"
              >
                <img
                  :src="toPngDataUrl(row.locator_template_image)"
                  :alt="row.locator_name || '模板'"
                  class="template-thumb"
                />
              </button>
              <span v-else class="muted">—</span>
            </span>
            <p class="auto-step-col auto-step-col-desc auto-step-desc">{{ summarizeStep(row) }}</p>
          </div>
        </div>
        <div v-else-if="!loading" class="auto-empty">
          <p class="auto-empty-title">无步骤快照</p>
        </div>
      </div>
    </div>

    <div class="auto-section">
      <div class="auto-section-head">
        <h3>执行日志</h3>
        <p>每一步的实际执行状态与说明</p>
      </div>
      <div class="auto-section-body">
        <div v-if="stepLogs.length" class="auto-step-table has-status">
          <div class="auto-step-row auto-step-head">
            <span class="auto-step-col auto-step-col-index">序号</span>
            <span class="auto-step-col auto-step-col-status">状态</span>
            <span class="auto-step-col auto-step-col-desc">步骤 / 说明</span>
          </div>
          <div v-for="(log, index) in stepLogs" :key="log.step_id || index" class="auto-step-row auto-step-item">
            <span class="auto-step-col auto-step-col-index">
              <span class="auto-step-index">{{ index + 1 }}</span>
            </span>
            <span class="auto-step-col auto-step-col-status">
              <span class="auto-status" :class="`auto-status-${log.status}`">
                {{ statusLabel(log.status) }}
              </span>
            </span>
            <div class="auto-step-col auto-step-col-desc">
              <p class="auto-step-desc">{{ log.summary || stepTypeLabel(log.step_type) }}</p>
              <p v-if="log.message" class="log-message">{{ log.message }}</p>
            </div>
          </div>
        </div>
        <div v-else-if="!loading" class="auto-empty">
          <p class="auto-empty-title">暂无执行日志</p>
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
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { automationApi } from '../api'
import { RUN_STATUS_LABELS, STEP_TYPE_LABELS, summarizeStep } from '../constants/automation'
import { toPngDataUrl } from '../utils/templateImage'

const route = useRoute()
const runId = computed(() => Number(route.params.id))

const run = ref(null)
const loading = ref(false)

const stepsSnapshot = computed(() => run.value?.steps_snapshot || [])
const stepLogs = computed(() => run.value?.step_logs || [])

const failureScreenshotUrl = computed(() => {
  const b64 = run.value?.failure_screenshot
  if (!b64) return ''
  return toPngDataUrl(b64)
})

const previewVisible = ref(false)
const previewUrl = ref('')
const previewTitle = ref('')

function openPreview(url, title = '图片预览') {
  if (!url) return
  previewUrl.value = url
  previewTitle.value = title || '图片预览'
  previewVisible.value = true
}

function closePreview() {
  previewVisible.value = false
  previewUrl.value = ''
  previewTitle.value = ''
}

function stepTypeLabel(value) {
  return STEP_TYPE_LABELS[value] || value
}

function stepTypeTagClass(type) {
  if (type === 'assert') return 'assert'
  if (type === 'wait') return 'wait'
  if (type === 'open_app') return 'app'
  return ''
}

function statusLabel(value) {
  return RUN_STATUS_LABELS[value] || value
}

function formatDateTime(value) {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

async function loadRun() {
  loading.value = true
  try {
    const { data } = await automationApi.getRun(runId.value)
    run.value = data
  } finally {
    loading.value = false
  }
}

onMounted(loadRun)
</script>

<style scoped>
.muted {
  color: var(--text-secondary);
  font-size: 13px;
}

.auto-step-table.has-template .auto-step-row.has-template {
  grid-template-columns: 56px 96px 72px minmax(0, 1fr);
}

.auto-step-col-template {
  display: flex;
  align-items: center;
}

.failure-shot-btn {
  margin: 0 22px 12px;
  padding: 0;
  border: none;
  background: none;
  cursor: zoom-in;
}

.failure-shot-box {
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
  max-width: 360px;
}

.failure-shot-img {
  display: block;
  width: 100%;
}

.failure-shot-caption {
  margin: 0 22px 22px;
  font-size: 13px;
  color: var(--text-secondary);
}

.log-message {
  margin: 6px 0 0;
  font-size: 13px;
  color: var(--muted);
  line-height: 1.5;
}

.preview-mask {
  z-index: 1200;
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
}

.template-thumb-btn {
  padding: 0;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  cursor: zoom-in;
  overflow: hidden;
  line-height: 0;
}

.template-thumb-btn:hover {
  border-color: var(--primary, #1677ff);
}

.template-thumb {
  display: block;
  width: 48px;
  height: 48px;
  object-fit: contain;
  background: repeating-conic-gradient(#e8e8e8 0% 25%, #fff 0% 50%) 50% / 12px 12px;
  image-rendering: pixelated;
}
</style>
