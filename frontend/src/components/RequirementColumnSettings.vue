<template>
  <div class="col-settings">
    <button type="button" class="btn btn-ghost" @click="emit('open')">自定义列</button>
    <div v-if="open" class="col-panel">
      <div class="col-panel-head">
        <strong>显示列</strong>
        <button type="button" class="btn-link" @click="emit('close')">×</button>
      </div>
      <p class="col-panel-tip">「需求名称」与「操作」始终显示，其余列可勾选。</p>
      <ul class="col-list">
        <li class="col-item locked">
          <span class="col-label">需求名称</span>
          <span class="col-tag">固定</span>
        </li>
        <li v-for="col in configurable" :key="col.id" class="col-item">
          <label class="col-check">
            <input
              type="checkbox"
              :checked="col.visible"
              @change="emit('toggle-column', col.id)"
            />
            <span>{{ col.label }}</span>
          </label>
        </li>
        <li v-if="showActions" class="col-item locked">
          <span class="col-label">操作</span>
          <span class="col-tag">固定</span>
        </li>
      </ul>
      <div class="col-panel-foot">
        <button type="button" class="btn" @click="emit('reset-draft')">恢复默认</button>
        <button type="button" class="btn btn-primary" @click="emit('apply')">确定</button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  open: { type: Boolean, default: false },
  configurable: { type: Array, default: () => [] },
  showActions: { type: Boolean, default: false },
})

const emit = defineEmits(['open', 'close', 'toggle-column', 'apply', 'reset-draft'])
</script>

<style scoped>
.col-settings {
  position: relative;
}
.col-panel {
  position: absolute;
  right: 0;
  top: calc(100% + 8px);
  z-index: 50;
  width: 280px;
  padding: 14px 16px;
  background: var(--card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
}
.col-panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.col-panel-tip {
  margin: 0 0 12px;
  font-size: 12px;
  color: var(--muted);
  line-height: 1.45;
}
.col-list {
  list-style: none;
  margin: 0;
  padding: 0;
  max-height: 320px;
  overflow-y: auto;
}
.col-item {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-light);
}
.col-item:last-child {
  border-bottom: none;
}
.col-item.locked {
  opacity: 0.75;
}
.col-check {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
}
.col-tag {
  margin-left: auto;
  font-size: 11px;
  color: var(--muted);
}
.col-panel-foot {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border-light);
}
</style>
