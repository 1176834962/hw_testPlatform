<template>
  <div class="platforms-page">
    <div class="card toolbar-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <select v-model="filter.env" class="select" style="width: 130px" @change="load">
            <option value="">全部环境</option>
            <option v-for="o in ENV_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
          </select>
          <select v-model="filter.region" class="select" style="width: 120px" @change="load">
            <option value="">全部区域</option>
            <option v-for="o in REGION_OPTIONS.filter((r) => r.value !== 'none')" :key="o.value" :value="o.value">
              {{ o.label }}
            </option>
          </select>
          <input
            v-model="keyword"
            class="input"
            style="width: 200px"
            placeholder="搜索帐号 / 链接 / 备注"
            @keyup.enter="load"
          />
          <button class="btn" @click="load">搜索</button>
        </div>
        <button v-if="auth.canEdit" class="btn btn-primary" @click="openCreate()">+ 新增记录</button>
      </div>
    </div>

    <div class="loading-overlay" :class="{ 'is-loading': loading }">
      <section
        v-for="group in groupedList"
        :key="group.platform"
        class="card platform-section"
      >
        <div class="platform-section-head">
          <div class="platform-title-wrap">
            <span class="platform-badge">{{ group.label }}</span>
            <h3 class="platform-section-title">{{ group.label }}</h3>
            <span class="platform-count">{{ group.items.length }} 条</span>
          </div>
          <button
            v-if="auth.canEdit"
            class="btn btn-ghost btn-sm"
            @click="openCreate(group.platform)"
          >
            + 添加
          </button>
        </div>

        <div v-if="group.items.length" class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>环境</th>
                <th>区域</th>
                <th>地址</th>
                <th>帐号</th>
                <th>密码</th>
                <th>备注</th>
                <th v-if="auth.canEdit" style="width: 120px">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in group.items" :key="row.id">
                <td>{{ envLabel(row.env) }}</td>
                <td>{{ row.env === 'online' ? regionLabel(row.region) : '-' }}</td>
                <td>
                  <a v-if="row.url" :href="row.url" target="_blank" rel="noopener" :title="row.url">打开链接</a>
                  <span v-else class="muted">-</span>
                </td>
                <td>
                  <button
                    v-if="row.username"
                    type="button"
                    class="copy-cell"
                    title="点击复制帐号"
                    @click="copyText(row.username, '帐号')"
                  >
                    {{ row.username }}
                  </button>
                  <span v-else class="muted">-</span>
                </td>
                <td>
                  <span v-if="row.password" class="pwd-cell">
                    <button
                      type="button"
                      class="copy-cell copy-cell-mono"
                      title="点击复制密码"
                      @click="copyText(row.password, '密码')"
                    >
                      {{ showPwd[row.id] ? row.password : '••••••••' }}
                    </button>
                    <button class="btn-link" type="button" @click="togglePwd(row.id)">
                      {{ showPwd[row.id] ? '隐藏' : '显示' }}
                    </button>
                  </span>
                  <span v-else class="muted">-</span>
                </td>
                <td>{{ row.remark || '-' }}</td>
                <td v-if="auth.canEdit">
                  <button class="btn-link" @click="openEdit(row)">编辑</button>
                  <button class="btn-link danger" @click="confirmDelete(row.id)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-else class="platform-empty">该平台下暂无记录</p>
      </section>

      <p v-if="!loading && list.length === 0" class="card empty-all" style="text-align: center; color: var(--muted)">
        暂无平台帐号数据
      </p>
    </div>

    <div v-if="visible" class="modal-mask" @click.self="visible = false">
      <div class="modal" style="max-width: 560px">
        <div class="modal-header">
          <span>{{ editing ? '编辑平台帐号' : '新增平台帐号' }}</span>
          <button class="btn-link" @click="visible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-grid">
            <div class="form-row">
              <label>平台 *</label>
              <select v-model="form.platform" class="select" :disabled="editing">
                <option v-for="o in PLATFORM_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
              </select>
            </div>
            <div class="form-row">
              <label>环境 *</label>
              <select v-model="form.env" class="select" @change="onEnvChange">
                <option v-for="o in ENV_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
              </select>
            </div>
            <div class="form-row">
              <label>区域</label>
              <select v-model="form.region" class="select" :disabled="form.env !== 'online'">
                <option v-if="form.env !== 'online'" value="none">-</option>
                <template v-else>
                  <option
                    v-for="o in REGION_OPTIONS.filter((r) => r.value !== 'none')"
                    :key="o.value"
                    :value="o.value"
                  >
                    {{ o.label }}
                  </option>
                </template>
              </select>
            </div>
            <div class="form-row">
              <label>排序</label>
              <input v-model.number="form.sort_order" type="number" class="input" min="0" />
            </div>
          </div>
          <div class="form-row">
            <label>平台地址</label>
            <input v-model="form.url" class="input" placeholder="https://..." />
          </div>
          <div class="form-row">
            <label>帐号</label>
            <input v-model="form.username" class="input" />
          </div>
          <div class="form-row">
            <label>密码</label>
            <input v-model="form.password" type="text" class="input" autocomplete="off" />
          </div>
          <div class="form-row">
            <label>备注</label>
            <textarea v-model="form.remark" class="textarea" rows="2" />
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
import { computed, onMounted, reactive, ref } from 'vue'
import { message } from '../utils/message'
import { platformApi } from '../api'
import { useAuthStore } from '../stores/auth'
import {
  ENV_OPTIONS,
  REGION_OPTIONS,
  PLATFORM_OPTIONS,
  envLabel,
  regionLabel,
  platformLabel,
} from '../constants/labels'

const auth = useAuthStore()
const list = ref([])
const loading = ref(false)
const keyword = ref('')
const visible = ref(false)
const editing = ref(false)
const saving = ref(false)
const showPwd = ref({})
let editId = null

const filter = reactive({ env: '', region: '' })
const form = reactive({
  env: 'test',
  region: 'none',
  platform: 'business',
  url: '',
  username: '',
  password: '',
  remark: '',
  sort_order: 0,
})

const groupedList = computed(() => {
  const map = Object.fromEntries(PLATFORM_OPTIONS.map((p) => [p.value, []]))
  for (const row of list.value) {
    if (map[row.platform]) map[row.platform].push(row)
  }
  return PLATFORM_OPTIONS.map((p) => ({
    platform: p.value,
    label: p.label,
    items: map[p.value],
  }))
})

function togglePwd(id) {
  showPwd.value[id] = !showPwd.value[id]
}

async function copyText(text, label = '内容') {
  if (!text) return
  try {
    await navigator.clipboard.writeText(text)
    message.success(`${label}已复制`)
  } catch {
    message.error('复制失败，请手动复制')
  }
}

function onEnvChange() {
  if (form.env !== 'online') {
    form.region = 'none'
  } else if (form.region === 'none') {
    form.region = 'southeast_asia'
  }
}

async function load() {
  loading.value = true
  try {
    const params = { keyword: keyword.value }
    if (filter.env) params.env = filter.env
    if (filter.region) params.region = filter.region
    const { data } = await platformApi.list(params)
    list.value = data
  } finally {
    loading.value = false
  }
}

function openCreate(platform = 'business') {
  editing.value = false
  editId = null
  Object.assign(form, {
    env: 'test',
    region: 'none',
    platform,
    url: '',
    username: '',
    password: '',
    remark: '',
    sort_order: 0,
  })
  visible.value = true
}

function openEdit(row) {
  editing.value = true
  editId = row.id
  Object.assign(form, {
    env: row.env,
    region: row.region,
    platform: row.platform,
    url: row.url,
    username: row.username,
    password: row.password,
    remark: row.remark,
    sort_order: row.sort_order,
  })
  visible.value = true
}

async function onSave() {
  saving.value = true
  try {
    const payload = { ...form }
    if (payload.env !== 'online') payload.region = 'none'
    if (editing.value) {
      await platformApi.update(editId, payload)
      message.success('已更新')
    } else {
      await platformApi.create(payload)
      message.success('已创建')
    }
    visible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

function confirmDelete(id) {
  if (window.confirm('确认删除该记录？')) onDelete(id)
}

async function onDelete(id) {
  await platformApi.remove(id)
  message.success('已删除')
  await load()
}

onMounted(load)
</script>

<style scoped>
.platforms-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.platforms-page .loading-overlay {
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.toolbar-card {
  padding: 16px 20px;
}
.platform-section {
  padding: 0;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.platform-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: linear-gradient(135deg, var(--brand-teal-light) 0%, var(--brand-blue-light) 100%);
  border-bottom: 1px solid rgba(0, 168, 150, 0.2);
}
.platform-title-wrap {
  display: flex;
  align-items: center;
  gap: 12px;
}
.platform-badge {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: linear-gradient(135deg, var(--eco), var(--primary));
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  letter-spacing: 0.02em;
}
.platform-section-title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: var(--text);
}
.platform-count {
  font-size: 13px;
  color: var(--muted);
  font-weight: 500;
}
.btn-sm {
  padding: 6px 12px;
  font-size: 13px;
}
.platform-section .table-wrap {
  border: none;
  border-radius: 0;
}
.platform-empty {
  margin: 0;
  padding: 24px;
  text-align: center;
  color: var(--muted);
  font-size: 14px;
}
.empty-all {
  padding: 48px;
}
.pwd-cell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}
.copy-cell {
  border: none;
  background: none;
  padding: 2px 4px;
  margin: -2px -4px;
  font: inherit;
  color: inherit;
  cursor: pointer;
  border-radius: 4px;
  text-align: left;
  transition: background var(--transition), color var(--transition);
}
.copy-cell:hover {
  background: rgba(0, 168, 150, 0.1);
  color: var(--brand-teal-dark);
}
.copy-cell-mono {
  font-family: ui-monospace, monospace;
}
.data-table a {
  max-width: 200px;
}
</style>
