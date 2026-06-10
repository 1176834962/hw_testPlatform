<template>
  <div class="pie-card">
    <h3 class="pie-title">{{ title }}</h3>
    <p v-if="subtitle" class="pie-sub">{{ subtitle }}</p>
    <div v-if="!total" class="pie-empty">该月暂无数据</div>
    <div v-else class="pie-body">
      <svg :viewBox="`0 0 ${size} ${size}`" class="pie-svg" role="img" :aria-label="title">
        <circle
          :cx="cx"
          :cy="cy"
          :r="r"
          fill="none"
          stroke="#e2eaf3"
          stroke-width="2"
        />
        <path
          v-for="(seg, idx) in segments"
          :key="idx"
          :d="seg.path"
          :fill="seg.color"
          stroke="#fff"
          stroke-width="1.5"
        />
        <text :x="cx" :y="cy - 6" text-anchor="middle" class="pie-center-num">{{ totalDisplay }}</text>
        <text :x="cx" :y="cy + 14" text-anchor="middle" class="pie-center-label">合计{{ valueUnit }}</text>
      </svg>
      <ul class="pie-legend">
        <li v-for="seg in segments" :key="seg.label" class="legend-item">
          <span class="legend-dot" :style="{ background: seg.color }"></span>
          <span class="legend-name">{{ seg.label }}</span>
          <span class="legend-val">{{ formatValue(seg.value) }}</span>
          <span class="legend-pct">{{ seg.percent }}%</span>
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  slices: {
    type: Array,
    default: () => [],
  },
  /** 图例与中心合计后缀，如「 h」表示工时 */
  valueUnit: { type: String, default: '' },
  decimalPlaces: { type: Number, default: 0 },
})

const size = 220
const cx = size / 2
const cy = size / 2
const r = 88

const total = computed(() =>
  props.slices.reduce((sum, item) => sum + (Number(item.value) || 0), 0)
)

function formatValue(n) {
  const num = Number(n) || 0
  if (props.decimalPlaces > 0) {
    return num.toFixed(props.decimalPlaces)
  }
  return String(Math.round(num))
}

const totalDisplay = computed(() => formatValue(total.value))

function polar(cx, cy, radius, angle) {
  return {
    x: cx + radius * Math.cos(angle),
    y: cy + radius * Math.sin(angle),
  }
}

function arcPath(start, end) {
  const startPt = polar(cx, cy, r, start)
  const endPt = polar(cx, cy, r, end)
  const large = end - start > Math.PI ? 1 : 0
  return `M ${cx} ${cy} L ${startPt.x} ${startPt.y} A ${r} ${r} 0 ${large} 1 ${endPt.x} ${endPt.y} Z`
}

const segments = computed(() => {
  const sum = total.value
  if (!sum) return []
  let angle = -Math.PI / 2
  return props.slices
    .filter((item) => Number(item.value) > 0)
    .map((item) => {
      const value = Number(item.value)
      const sweep = (value / sum) * Math.PI * 2
      const start = angle
      const end = angle + sweep
      angle = end
      return {
        label: item.label,
        value,
        color: item.color || '#94a3b8',
        percent: ((value / sum) * 100).toFixed(1),
        path: arcPath(start, end),
      }
    })
})
</script>

<style scoped>
.pie-card {
  flex: 1;
  min-width: 280px;
  padding: 18px 20px;
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  background: #fafbfc;
}
.pie-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}
.pie-sub {
  margin: 6px 0 0;
  font-size: 12px;
  color: var(--muted);
}
.pie-empty {
  margin-top: 40px;
  text-align: center;
  color: var(--muted);
  font-size: 14px;
}
.pie-body {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 20px;
  margin-top: 12px;
}
.pie-svg {
  width: 200px;
  height: 200px;
  flex-shrink: 0;
}
.pie-center-num {
  font-size: 22px;
  font-weight: 700;
  fill: var(--text);
}
.pie-center-label {
  font-size: 11px;
  fill: var(--muted);
}
.pie-legend {
  list-style: none;
  margin: 0;
  padding: 0;
  min-width: 160px;
}
.legend-item {
  display: grid;
  grid-template-columns: 12px 1fr auto auto;
  gap: 8px;
  align-items: center;
  padding: 6px 0;
  font-size: 13px;
}
.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}
.legend-name {
  color: var(--text);
}
.legend-val {
  font-weight: 600;
  color: var(--text-secondary);
}
.legend-pct {
  color: var(--muted);
  font-size: 12px;
  min-width: 42px;
  text-align: right;
}
</style>
