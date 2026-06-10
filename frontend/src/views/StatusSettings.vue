<template>
  <div class="card">
    <div class="toolbar">
      <span style="color: var(--muted); font-size: 14px">版本进度可手动配置，用于需求统筹表</span>
      <button class="btn btn-primary" @click="openCreate">+ 新增状态</button>
    </div>
    <div class="table-wrap loading-overlay" :class="{ 'is-loading': loading }">
      <table class="data-table">
        <thead>
          <tr>
            <th>排序</th>
            <th>状态名称</th>
            <th>颜色</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in list" :key="row.id">
            <td>{{ row.sort_order }}</td>
            <td>{{ row.name }}</td>
            <td>
              <span class="tag" :style="{ background: row.color, color: '#fff', border: 'none' }">
                {{ row.name }}
              </span>
            </td>
            <td>
              <button class="btn-link danger" @click="confirmDelete(row.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="visible" class="modal-mask" @click.self="visible = false">
      <div class="modal" style="max-width: 400px">
        <div class="modal-header">
          <span>新增进度状态</span>
          <button class="btn-link" @click="visible = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <label>名称</label>
            <input v-model="form.name" class="input" placeholder="如：一轮评审、待提测" />
          </div>
          <div class="form-row">
            <label>排序</label>
            <input v-model.number="form.sort_order" type="number" class="input" min="0" />
          </div>
          <div class="form-row">
            <label>颜色</label>
            <input v-model="form.color" type="color" class="input" style="height: 40px; padding: 4px" />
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
import { statusApi } from '../api'

const list = ref([])
const loading = ref(false)
const visible = ref(false)
const saving = ref(false)

const form = reactive({ name: '', sort_order: 0, color: '#00a896' })

async function load() {
  loading.value = true
  try {
    const { data } = await statusApi.list()
    list.value = data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  Object.assign(form, { name: '', sort_order: list.value.length + 1, color: '#00a896' })
  visible.value = true
}

async function onSave() {
  if (!form.name.trim()) {
    message.error('请填写状态名称')
    return
  }
  saving.value = true
  try {
    await statusApi.create({ ...form })
    message.success('已添加')
    visible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

function confirmDelete(id) {
  if (window.confirm('删除后已关联需求将失去该状态，确认？')) onDelete(id)
}

async function onDelete(id) {
  await statusApi.remove(id)
  message.success('已删除')
  await load()
}

onMounted(load)
</script>
