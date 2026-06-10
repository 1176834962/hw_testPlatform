<template>
  <div>
    <div class="form-row">
      <label>需求名称 *</label>
      <input v-model="form.name" class="input" required />
    </div>
    <div class="form-row">
      <label>版本进度</label>
      <select v-model="form.progress_status_id" class="select">
        <option :value="null">请选择</option>
        <option v-for="s in statuses" :key="s.id" :value="s.id">{{ s.name }}</option>
      </select>
    </div>
    <div class="form-row">
      <label>测试人员</label>
      <div v-if="testerOptions.length" class="tester-picker">
        <label v-for="t in testerOptions" :key="t.id" class="tester-chip">
          <input type="checkbox" :value="t.label" v-model="selectedTesters" />
          <span>{{ t.label }}</span>
        </label>
      </div>
      <p v-else class="tester-empty">暂无测试人员，请管理员在「组员管理」中勾选「参与测试统计」</p>
    </div>
    <div class="form-grid">
      <div class="form-row">
        <label>一轮评审日期</label>
        <input v-model="form.round1_review_date" type="date" class="input" />
      </div>
      <div class="form-row">
        <label>二轮评审日期</label>
        <input v-model="form.round2_review_date" type="date" class="input" />
      </div>
      <div class="form-row">
        <label class="important">用例时间</label>
        <input v-model="form.case_review_time" type="date" class="input" />
      </div>
      <div class="form-row">
        <label class="important">提测时间</label>
        <input v-model="form.submit_test_time" type="date" class="input" />
      </div>
      <div class="form-row">
        <label>验收时间</label>
        <input v-model="form.smoke_pass_time" type="date" class="input" />
      </div>
      <div class="form-row">
        <label>测试完成时间</label>
        <input v-model="form.test_complete_time" type="date" class="input" />
      </div>
    </div>
    <div class="form-row">
      <label class="important">上线时间</label>
      <input v-model="form.online_time" type="date" class="input" />
    </div>
    <div class="form-row">
      <label>文档链接</label>
      <input v-model="form.doc_link" class="input" placeholder="https://..." />
    </div>
    <div class="form-row">
      <label>备注</label>
      <textarea v-model="form.remark" class="textarea" rows="2" />
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
  model: { type: Object, default: null },
  statuses: { type: Array, default: () => [] },
  testerOptions: { type: Array, default: () => [] },
})

const form = reactive(emptyForm())
const selectedTesters = ref([])

function emptyForm() {
  return {
    name: '',
    progress_status_id: null,
    testers: '',
    round1_review_date: '',
    round2_review_date: '',
    case_review_time: '',
    submit_test_time: '',
    smoke_pass_time: '',
    test_complete_time: '',
    online_time: '',
    doc_link: '',
    remark: '',
  }
}

function parseTesters(raw) {
  if (!raw) return []
  return raw
    .replace(/，/g, ',')
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
}

function normalizeDates(data) {
  const d = { ...data }
  for (const k of [
    'round1_review_date',
    'round2_review_date',
    'case_review_time',
    'submit_test_time',
    'smoke_pass_time',
    'test_complete_time',
    'online_time',
  ]) {
    d[k] = d[k] || ''
  }
  return d
}

watch(
  () => props.model,
  (m) => {
    Object.assign(form, emptyForm(), m ? normalizeDates(m) : {})
    selectedTesters.value = parseTesters(form.testers)
  },
  { immediate: true }
)

watch(selectedTesters, (names) => {
  form.testers = names.length ? names.join('，') : ''
})

function validate() {
  if (!form.name?.trim()) {
    throw new Error('请填写需求名称')
  }
}

const SUBMIT_KEYS = [
  'name',
  'progress_status_id',
  'testers',
  'round1_review_date',
  'round2_review_date',
  'case_review_time',
  'submit_test_time',
  'smoke_pass_time',
  'test_complete_time',
  'online_time',
  'doc_link',
  'remark',
]

const NULLABLE_KEYS = new Set([
  'progress_status_id',
  'round1_review_date',
  'round2_review_date',
  'case_review_time',
  'submit_test_time',
  'smoke_pass_time',
  'test_complete_time',
  'online_time',
])

function getData() {
  const payload = {}
  for (const k of SUBMIT_KEYS) {
    let v = form[k]
    if (NULLABLE_KEYS.has(k)) {
      if (v === '' || v === undefined) {
        payload[k] = null
        continue
      }
      if (k === 'progress_status_id') {
        payload[k] = Number(v)
        continue
      }
    }
    if (v == null && !NULLABLE_KEYS.has(k)) {
      v = ''
    }
    payload[k] = v
  }
  return payload
}

defineExpose({ validate, getData })
</script>

<style scoped>
.tester-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.tester-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  background: var(--bg);
  font-size: 14px;
  cursor: pointer;
  user-select: none;
  transition: border-color var(--transition), background var(--transition);
}
.tester-chip:has(input:checked) {
  border-color: var(--primary);
  background: var(--primary-light);
  color: var(--brand-teal-dark);
}
.tester-chip input {
  margin: 0;
}
.tester-empty {
  margin: 0;
  font-size: 13px;
  color: var(--muted);
}
</style>
