<template>
  <div class="card">
    <div class="toolbar">
      <div class="toolbar-left">
        <input
          v-model="keyword"
          class="input"
          style="width: 260px"
          placeholder="搜索文档名称"
          @keyup.enter="load"
        />
        <button class="btn" @click="load">搜索</button>
      </div>
      <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreate">+ 新增文档</button>
    </div>

    <div class="table-wrap documents-table-wrapper loading-overlay" :class="{ 'is-loading': loading }">
      <table class="data-table documents-table">
        <thead>
          <tr>
            <th style="width: 56px">排序</th>
            <th>文档名称</th>
            <th style="min-width: 280px">文档地址</th>
            <th v-if="auth.canEdit" style="width: 120px">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in list" :key="row.id">
            <td>{{ row.sort_order }}</td>
            <td><strong>{{ row.name }}</strong></td>
            <td class="link-td">
              <div
                class="link-popover-wrap"
                :class="{ 'is-open': activePopoverId === row.id }"
                @mouseenter="openPopover(row.id)"
                @mouseleave="scheduleClosePopover"
              >
                <span class="link-trigger">{{ truncateUrl(row.url) }}</span>
                <div
                  class="link-popover-bubble"
                  role="tooltip"
                  @mouseenter="openPopover(row.id)"
                  @mouseleave="scheduleClosePopover"
                >
                  <p class="bubble-url">{{ row.url }}</p>
                  <div class="bubble-actions">
                    <a :href="row.url" target="_blank" rel="noopener" class="bubble-btn primary">打开</a>
                    <button type="button" class="bubble-btn" @click.stop="copyLink(row.url)">复制链接</button>
                  </div>
                </div>
              </div>
            </td>
            <td v-if="auth.canEdit">
              <button class="btn-link" @click="openEdit(row)">编辑</button>
              <button class="btn-link danger" @click="confirmDelete(row.id)">删除</button>
            </td>
          </tr>
          <tr v-if="!loading && list.length === 0">
            <td :colspan="auth.canEdit ? 4 : 3" style="text-align: center; color: var(--muted)">
              暂无文档
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="visible" class="modal-mask" @click.self="visible = false">
      <div class="modal">
        <div class="modal-header">
          <span>{{ editing ? '编辑文档' : '新增文档' }}</span>
          <button class="btn-link" @click="visible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>文档名称 *</label>
            <input v-model="form.name" class="input" />
          </div>
          <div class="form-row">
            <label>文档地址 *</label>
            <input v-model="form.url" class="input" placeholder="https://..." />
          </div>
          <div class="form-row">
            <label>排序</label>
            <input v-model.number="form.sort_order" type="number" class="input" min="0" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="visible = false">取消</button>
          <button class="btn btn-primary" :disabled="saving" @click="onSave">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { message } from '../utils/message'
import { documentApi } from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const list = ref([])
const loading = ref(false)
const keyword = ref('')
const visible = ref(false)
const editing = ref(false)
const saving = ref(false)
let editId = null

const form = reactive({ name: '', url: '', sort_order: 0 })
const activePopoverId = ref(null)
let popoverCloseTimer = null

function openPopover(id) {
  if (popoverCloseTimer) {
    clearTimeout(popoverCloseTimer)
    popoverCloseTimer = null
  }
  activePopoverId.value = id
}

function scheduleClosePopover() {
  if (popoverCloseTimer) clearTimeout(popoverCloseTimer)
  popoverCloseTimer = setTimeout(() => {
    activePopoverId.value = null
    popoverCloseTimer = null
  }, 350)
}

function truncateUrl(url, max = 48) {
  if (!url) return '-'
  return url.length > max ? url.slice(0, max) + '…' : url
}

async function copyLink(url) {
  try {
    await navigator.clipboard.writeText(url)
    message.success('链接已复制')
  } catch {
    message.error('复制失败，请手动复制')
  }
}

async function load() {
  loading.value = true
  try {
    const { data } = await documentApi.list(keyword.value)
    list.value = data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editing.value = false
  editId = null
  Object.assign(form, { name: '', url: '', sort_order: list.value.length })
  visible.value = true
}

function openEdit(row) {
  editing.value = true
  editId = row.id
  Object.assign(form, { name: row.name, url: row.url, sort_order: row.sort_order })
  visible.value = true
}

async function onSave() {
  if (!form.name.trim() || !form.url.trim()) {
    message.error('请填写文档名称和地址')
    return
  }
  saving.value = true
  try {
    const payload = { name: form.name, url: form.url, sort_order: form.sort_order }
    if (editing.value) {
      await documentApi.update(editId, payload)
      message.success('已更新')
    } else {
      await documentApi.create(payload)
      message.success('已创建')
    }
    visible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

function confirmDelete(id) {
  if (window.confirm('确认删除该文档？')) onDelete(id)
}

async function onDelete(id) {
  await documentApi.remove(id)
  message.success('已删除')
  await load()
}

onMounted(load)
</script>

<style scoped>
.documents-table :deep(tbody td) {
  white-space: normal;
}
.table-wrap.documents-table-wrapper {
  overflow: visible;
}
.link-td {
  overflow: visible !important;
}
.link-popover-wrap {
  position: relative;
  display: inline-block;
  max-width: 100%;
}
.link-popover-wrap.is-open::after {
  content: '';
  position: absolute;
  left: 0;
  top: 100%;
  width: 300px;
  height: 14px;
  z-index: 49;
}
.link-trigger {
  color: var(--primary);
  font-size: 13px;
  cursor: default;
  display: inline-block;
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  border-bottom: 1px dashed var(--primary-muted);
  transition: color 0.15s ease;
}
.link-popover-bubble {
  position: absolute;
  left: 0;
  top: calc(100% + 6px);
  z-index: 50;
  min-width: 280px;
  max-width: 420px;
  padding: 12px 14px;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-lg);
  opacity: 0;
  visibility: hidden;
  transform: translateY(-4px);
  transition: opacity 0.15s ease, visibility 0.15s ease, transform 0.15s ease;
  pointer-events: none;
}
.link-popover-bubble::before {
  content: '';
  position: absolute;
  left: 20px;
  top: -6px;
  width: 10px;
  height: 10px;
  background: var(--card);
  border-left: 1px solid var(--border);
  border-top: 1px solid var(--border);
  transform: rotate(45deg);
}
.link-popover-wrap.is-open .link-popover-bubble {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
  pointer-events: auto;
}
.link-popover-wrap.is-open .link-trigger {
  color: var(--primary-hover);
}
.bubble-url {
  margin: 0 0 10px;
  font-size: 12px;
  line-height: 1.5;
  color: var(--text-secondary);
  word-break: break-all;
  max-height: 72px;
  overflow-y: auto;
}
.bubble-actions {
  display: flex;
  gap: 8px;
}
.bubble-btn {
  flex: 1;
  padding: 7px 12px;
  font-size: 13px;
  font-weight: 500;
  font-family: inherit;
  text-align: center;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text-secondary);
  cursor: pointer;
  text-decoration: none;
  transition: all 0.15s ease;
}
.bubble-btn:hover {
  border-color: var(--primary-muted);
  color: var(--primary);
  background: var(--primary-light);
}
.bubble-btn.primary {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
}
.bubble-btn.primary:hover {
  background: var(--primary-hover);
  border-color: var(--primary-hover);
  color: #fff;
}
</style>
