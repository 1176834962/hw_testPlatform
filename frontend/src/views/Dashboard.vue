<template>
  <div class="dashboard loading-overlay" :class="{ 'is-loading': loading }">
    <!-- 项目模块 -->
    <section class="card section-card">
      <div class="section-head">
        <div>
          <h2 class="section-title">项目模块</h2>
          <p class="section-desc">测试中需求的禅道 Bug 统计（按创建者）</p>
        </div>
        <span class="section-badge testing">{{ testingList.length }} 项</span>
      </div>

      <div v-if="!loading && !testingList.length" class="empty-block">暂无「测试中」需求</div>

      <div v-for="item in testingList" :key="item.id" class="project-panel">
        <div class="project-panel-head">
          <div class="project-main">
            <h3 class="project-name">{{ item.name }}</h3>
            <div class="project-meta">
              <span
                v-if="item.progress_status_name"
                class="tag tag-primary"
                :style="{
                  color: item.progress_status_color,
                  background: (item.progress_status_color || '#999') + '18',
                }"
              >
                {{ item.progress_status_name }}
              </span>
              <span v-if="item.iteration_code" class="meta-chip">迭代 {{ item.iteration_code }}</span>
              <span v-else class="meta-chip muted-chip">未匹配迭代</span>
              <span class="meta-chip">测试：{{ item.testers || '-' }}</span>
              <span class="meta-chip">上线 {{ item.online_time || '未定' }}</span>
            </div>
          </div>
          <div v-if="item.zentao_linked" class="project-totals">
            <div class="total-item">
              <span class="total-num warn">{{ item.bugs_unclosed ?? 0 }}</span>
              <span class="total-label">未关闭 Bug</span>
            </div>
            <div class="total-item">
              <span class="total-num resolved">{{ item.bugs_resolved ?? 0 }}</span>
              <span class="total-label">已解决 Bug</span>
            </div>
            <div class="total-item">
              <span class="total-num ok">{{ item.bugs_closed ?? 0 }}</span>
              <span class="total-label">已关闭 Bug</span>
            </div>
          </div>
          <div v-else class="zentao-off">禅道未匹配或未配置</div>
        </div>

        <div v-if="item.tester_stats?.length" class="table-wrap">
          <table class="data-table tester-table">
            <thead>
              <tr>
                <th>测试人员</th>
                <th>未关闭 Bug（创建）</th>
                <th>已解决 Bug（创建）</th>
                <th>已关闭 Bug（创建）</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in item.tester_stats" :key="p.tester_name">
                <td><strong>{{ p.tester_name }}</strong></td>
                <td class="cell-warn">{{ p.bugs_unclosed }}</td>
                <td class="cell-resolved">{{ p.bugs_resolved ?? 0 }}</td>
                <td class="cell-ok">{{ p.bugs_closed }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- 人员模块 -->
    <section class="card section-card">
      <div class="section-head">
        <div>
          <h2 class="section-title">人员模块</h2>
          <p class="section-desc">
            郑志、史山来、李杰、丘其超 · 任务/规模按完成月份（指派给），Bug 按创建月份（创建者）
          </p>
        </div>
      </div>

      <div v-if="personnelLoading" class="empty-block personnel-loading">
        人员统计加载中（首次约 1～2 分钟，请稍候）…
      </div>
      <div v-else-if="!personnel.zentao_linked" class="empty-block">
        禅道未配置或连接失败，无法加载人员统计
      </div>
      <div v-else-if="!personnel.months?.length" class="empty-block">
        暂无按月统计数据
      </div>
      <div v-else class="personnel-charts">
        <div class="personnel-toolbar">
          <label class="month-filter">
            <span>统计月份</span>
            <select v-model="selectedMonth" class="select month-select">
              <option v-for="m in personnel.months" :key="m" :value="m">
                {{ monthLabel(m) }}
              </option>
            </select>
          </label>
        </div>
        <div class="pie-row">
          <PersonnelPieChart
            title="Bug 分布"
            :slices="bugSlices"
          />
          <PersonnelPieChart
            title="任务分布"
            :slices="taskSlices"
          />
          <PersonnelPieChart
            title="规模"
            :slices="scaleSlices"
            value-unit=" h"
            :decimal-places="1"
          />
        </div>
      </div>
    </section>

    <!-- 待提测 + 延期 -->
    <div class="dual-sections">
      <section class="card section-card">
        <div class="section-head">
          <h2 class="section-title">待提测</h2>
          <span class="section-badge pending">{{ pendingList.length }}</span>
        </div>
        <div v-if="!pendingList.length" class="empty-block sm">暂无</div>
        <ul v-else class="simple-list">
          <li v-for="row in pendingList" :key="row.id" class="simple-item">
            <div class="simple-name">{{ row.name }}</div>
            <div class="simple-meta">
              <span>{{ row.testers || '-' }}</span>
              <span>提测 {{ row.submit_test_time || '未定' }}</span>
              <span>上线 {{ row.online_time || '未定' }}</span>
            </div>
          </li>
        </ul>
        <router-link to="/requirements" class="section-link">项目管理 →</router-link>
      </section>

      <section class="card section-card section-delayed">
        <div class="section-head">
          <h2 class="section-title">延期</h2>
          <span class="section-badge delayed">{{ delayedList.length }}</span>
        </div>
        <div v-if="!delayedList.length" class="empty-block sm">暂无</div>
        <ul v-else class="simple-list">
          <li v-for="row in delayedList" :key="row.id" class="simple-item">
            <div class="simple-name">{{ row.name }}</div>
            <div class="simple-meta">
              <span>{{ row.testers || '-' }}</span>
              <span>上线 {{ row.online_time || '未定' }}</span>
            </div>
          </li>
        </ul>
        <router-link to="/requirements" class="section-link">项目管理 →</router-link>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import PersonnelPieChart from '../components/PersonnelPieChart.vue'
import { colorForTester, setTesterColorMap } from '../constants/testerColors'
import { dashboardApi, testerApi } from '../api'

const overview = ref(null)
const personnelData = ref(null)
const loading = ref(false)
const personnelLoading = ref(false)

const testingList = computed(() => overview.value?.testing_projects || [])
const pendingList = computed(() => overview.value?.pending_submit || [])
const delayedList = computed(() => overview.value?.delayed_projects || [])
const personnel = computed(
  () =>
    personnelData.value || {
      zentao_linked: false,
      months: [],
      rows: [],
    }
)

const selectedMonth = ref('')

watch(
  () => personnel.value.months,
  (months) => {
    if (!months?.length) {
      selectedMonth.value = ''
      return
    }
    if (!months.includes(selectedMonth.value)) {
      selectedMonth.value = months[0]
    }
  },
  { immediate: true }
)

function monthLabel(month) {
  const m = /^(\d{4})-(\d{2})$/.exec(month)
  if (!m) return month
  return `${m[1]}年${parseInt(m[2], 10)}月`
}

function buildSlices(metric) {
  const month = selectedMonth.value
  if (!month) return []
  return (personnel.value.rows || []).map((row) => {
    const cell = (row.by_month || []).find((c) => c.month === month)
    let value = 0
    if (metric === 'bugs') value = cell?.bugs_total ?? 0
    else if (metric === 'tasks') value = cell?.tasks ?? 0
    else if (metric === 'consumed') value = cell?.consumed ?? 0
    return {
      label: row.tester_name,
      value,
      color: colorForTester(row.tester_name),
    }
  })
}

const bugSlices = computed(() => buildSlices('bugs'))
const taskSlices = computed(() => buildSlices('tasks'))
const scaleSlices = computed(() => buildSlices('consumed'))

async function loadOverview() {
  loading.value = true
  try {
    const { data } = await dashboardApi.overview()
    overview.value = data
  } finally {
    loading.value = false
  }
}

async function loadPersonnel() {
  personnelLoading.value = true
  try {
    const { data } = await dashboardApi.personnel()
    personnelData.value = data
  } finally {
    personnelLoading.value = false
  }
}

async function loadTesterColors() {
  try {
    const { data } = await testerApi.list()
    setTesterColorMap(Object.fromEntries((data || []).map((t) => [t.label, t.chart_color])))
  } catch {
    /* 饼图配色回退默认 */
  }
}

onMounted(async () => {
  await loadTesterColors()
  await loadOverview()
  loadPersonnel()
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-card {
  padding: 22px 24px;
}
.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
}
.section-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}
.section-desc {
  margin: 6px 0 0;
  font-size: 13px;
  color: var(--muted);
}
.section-badge {
  flex-shrink: 0;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
}
.section-badge.testing {
  background: rgba(43, 108, 176, 0.12);
  color: var(--brand-blue);
}
.section-badge.pending {
  background: rgba(100, 116, 139, 0.12);
  color: #64748b;
}
.section-badge.delayed {
  background: rgba(220, 38, 38, 0.1);
  color: #dc2626;
}

.personnel-loading {
  min-height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.personnel-charts {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.personnel-toolbar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.month-filter {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: var(--text-secondary);
}
.month-select {
  width: auto;
  min-width: 160px;
}
.pie-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
}

.project-panel {
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  margin-bottom: 16px;
  overflow: hidden;
  background: #fafbfc;
}
.project-panel:last-child {
  margin-bottom: 0;
}
.project-panel-head {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  justify-content: space-between;
  padding: 16px 18px;
  background: linear-gradient(135deg, var(--brand-blue-light) 0%, #fff 100%);
  border-bottom: 1px solid var(--border-light);
}
.project-name {
  margin: 0 0 10px;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.4;
}
.project-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.meta-chip {
  font-size: 12px;
  color: var(--text-secondary);
  background: var(--card);
  padding: 3px 10px;
  border-radius: 6px;
  border: 1px solid var(--border-light);
}
.muted-chip {
  color: var(--muted);
}

.project-totals {
  display: flex;
  gap: 20px;
  flex-shrink: 0;
}
.total-item {
  text-align: center;
  min-width: 72px;
}
.total-num {
  display: block;
  font-size: 26px;
  font-weight: 700;
  line-height: 1.2;
  color: var(--text);
}
.total-num.warn {
  color: #d97706;
}
.total-num.resolved {
  color: #2563eb;
}
.total-num.ok {
  color: var(--brand-green-dark);
}
.total-label {
  font-size: 11px;
  color: var(--muted);
  margin-top: 4px;
}
.zentao-off {
  font-size: 13px;
  color: var(--muted);
  align-self: center;
}

.tester-table th,
.tester-table td {
  text-align: center;
}
.tester-table td:first-child,
.tester-table th:first-child {
  text-align: left;
}
.cell-warn {
  color: #b45309;
  font-weight: 600;
}
.cell-resolved {
  color: #1d4ed8;
  font-weight: 600;
}
.cell-ok {
  color: var(--brand-green-dark);
  font-weight: 600;
}

.dual-sections {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}
@media (max-width: 1000px) {
  .dual-sections {
    grid-template-columns: 1fr;
  }
}
.section-delayed {
  border-color: rgba(220, 38, 38, 0.15);
}
.simple-list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.simple-item {
  padding: 12px 0;
  border-bottom: 1px solid var(--border-light);
}
.simple-item:last-child {
  border-bottom: none;
}
.simple-name {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 6px;
  line-height: 1.4;
}
.simple-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 12px;
  color: var(--muted);
}
.section-link {
  display: inline-block;
  margin-top: 14px;
  font-size: 13px;
  color: var(--brand-teal);
  text-decoration: none;
  font-weight: 500;
}
.section-link:hover {
  text-decoration: underline;
}
.empty-block {
  text-align: center;
  color: var(--muted);
  padding: 32px 16px;
  font-size: 14px;
}
.empty-block.sm {
  padding: 16px;
}
</style>
