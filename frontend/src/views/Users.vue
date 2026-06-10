<template>
  <div class="card">
    <div class="toolbar">
      <span class="toolbar-hint">仅管理员可新增组员，并分配「只读」或「可编辑」数据权限</span>
      <button class="btn btn-primary" @click="openCreate">+ 新增组员</button>
    </div>
    <div class="table-wrap loading-overlay" :class="{ 'is-loading': loading }">
      <table class="data-table">
        <thead>
          <tr>
            <th>用户名</th>
            <th>显示名</th>
            <th>身份</th>
            <th>数据权限</th>
            <th>测试统计</th>
            <th>状态</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in list" :key="row.id">
            <td>{{ row.username }}</td>
            <td>{{ row.display_name }}</td>
            <td><span class="tag tag-info">组员</span></td>
            <td>
              <span class="tag" :class="row.permission === 'edit' ? 'tag-success' : 'tag-info'">
                {{ memberPermissionLabel(row.permission) }}
              </span>
            </td>
            <td>
              <span v-if="row.is_tester" class="tag tag-primary">
                {{ row.tester_label || row.display_name }}
              </span>
              <span v-else class="muted">-</span>
            </td>
            <td>
              <span class="tag" :class="row.is_active ? 'tag-success' : 'tag-danger'">
                {{ row.is_active ? '启用' : '禁用' }}
              </span>
            </td>
            <td>{{ formatTime(row.created_at) }}</td>
            <td>
              <button class="btn-link" @click="openEdit(row)">编辑</button>
              <button class="btn-link danger" @click="confirmDelete(row.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="visible" class="modal-mask" @click.self="visible = false">
      <div class="modal" style="max-width: 480px">
        <div class="modal-header">
          <span>{{ editing ? '编辑组员' : '新增组员' }}</span>
          <button class="btn-link" @click="visible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>用户名</label>
            <input v-model="form.username" class="input" :disabled="editing" required />
          </div>
          <div class="form-row">
            <label>显示名</label>
            <input v-model="form.display_name" class="input" />
          </div>
          <div class="form-row">
            <label>身份</label>
            <span class="readonly-field">组员</span>
          </div>
          <div class="form-row">
            <label>数据权限</label>
            <label><input type="radio" v-model="form.permission" value="view" /> 只读</label>
            <label style="margin-left: 12px">
              <input type="radio" v-model="form.permission" value="edit" /> 可编辑
            </label>
          </div>
          <div class="form-row">
            <label>{{ editing ? '新密码（不修改留空）' : '密码' }}</label>
            <input v-model="form.password" type="password" class="input" />
          </div>
          <div class="form-row tester-section">
            <label><input type="checkbox" v-model="form.is_tester" /> 参与测试统计</label>
            <p class="field-hint">勾选后出现在需求表单的测试人员选项，并纳入看板人员统计与 Bug 提醒</p>
          </div>
          <template v-if="form.is_tester">
            <div class="form-row">
              <label>统计/禅道显示名</label>
              <input
                v-model="form.tester_label"
                class="input"
                placeholder="默认同「显示名」，如：郑志"
              />
            </div>
            <div class="form-row">
              <label>禅道帐号别名</label>
              <input
                v-model="form.zentao_aliases"
                class="input"
                placeholder="逗号分隔，如：zhengzhi"
              />
            </div>
            <div class="form-row">
              <label>手机号</label>
              <input v-model="form.phone" class="input" placeholder="企业微信 @ 用" />
            </div>
          </template>
          <div v-if="editing" class="form-row">
            <label><input type="checkbox" v-model="form.is_active" /> 启用账号</label>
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
import { getMemberPermissionLabel } from '../constants/roles'
import { message } from '../utils/message'
import { userApi } from '../api'

const memberPermissionLabel = getMemberPermissionLabel

const list = ref([])
const loading = ref(false)
const visible = ref(false)
const editing = ref(false)
const saving = ref(false)
let editId = null

const form = reactive({
  username: '',
  display_name: '',
  permission: 'view',
  password: '',
  is_active: true,
  is_tester: false,
  tester_label: '',
  zentao_aliases: '',
  phone: '',
})

function formatTime(t) {
  return t ? new Date(t).toLocaleString('zh-CN') : ''
}

async function load() {
  loading.value = true
  try {
    const { data } = await userApi.list()
    list.value = data
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, {
    username: '',
    display_name: '',
    permission: 'view',
    password: '',
    is_active: true,
    is_tester: false,
    tester_label: '',
    zentao_aliases: '',
    phone: '',
  })
}

function openCreate() {
  editing.value = false
  editId = null
  resetForm()
  visible.value = true
}

function openEdit(row) {
  editing.value = true
  editId = row.id
  Object.assign(form, {
    username: row.username,
    display_name: row.display_name,
    permission: row.permission,
    password: '',
    is_active: row.is_active,
    is_tester: !!row.is_tester,
    tester_label: row.tester_label || '',
    zentao_aliases: row.zentao_aliases || '',
    phone: row.phone || '',
  })
  visible.value = true
}

async function onSave() {
  if (!editing.value && (!form.password || form.password.length < 6)) {
    message.error('密码至少6位')
    return
  }
  if (editing.value && form.password && form.password.length < 6) {
    message.error('密码至少6位')
    return
  }
  saving.value = true
  try {
    if (editing.value) {
      const payload = {
        display_name: form.display_name,
        permission: form.permission,
        is_active: form.is_active,
        is_tester: form.is_tester,
        tester_label: form.tester_label,
        zentao_aliases: form.zentao_aliases,
        phone: form.phone,
      }
      if (form.password) payload.password = form.password
      await userApi.update(editId, payload)
      message.success('已更新')
    } else {
      await userApi.create({
        username: form.username,
        display_name: form.display_name || form.username,
        permission: form.permission,
        password: form.password,
        is_tester: form.is_tester,
        tester_label: form.tester_label,
        zentao_aliases: form.zentao_aliases,
        phone: form.phone,
      })
      message.success('已创建')
    }
    visible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

function confirmDelete(id) {
  if (window.confirm('确认删除该组员账号？')) onDelete(id)
}

async function onDelete(id) {
  await userApi.remove(id)
  message.success('已删除')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar-hint {
  color: var(--muted);
  font-size: 14px;
}
.readonly-field {
  font-size: 14px;
  color: var(--text-secondary);
}
.tester-section {
  margin-top: 4px;
}
.field-hint {
  margin: 6px 0 0;
  font-size: 12px;
  color: var(--muted);
  line-height: 1.5;
}
</style>
