<template>
  <div class="agent-bar" :class="{ ready: agentReady, error: agentChecked && !agentReady }">
    <div class="agent-bar-main">
      <span class="agent-dot" />
      <div class="agent-text">
        <strong>{{ statusTitle }}</strong>
        <span v-if="agentReady && agentStatus?.serial" class="agent-sub">
          设备 {{ agentStatus.serial }}
        </span>
        <span v-else-if="agentChecked && !agentReady" class="agent-sub">
          {{ agentStatus?.message || '请 USB 连接手机并启动本机助手' }}
        </span>
        <span v-else class="agent-sub">正在检测本机助手…</span>
      </div>
    </div>
    <div class="agent-actions">
      <button class="btn btn-sm" :disabled="checking" @click="checkAgent">
        {{ checking ? '检测中…' : '重新检测' }}
      </button>
      <button v-if="!agentReady" class="btn btn-sm btn-primary" @click="openStarter">
        一键启动本机助手
      </button>
    </div>
  </div>

  <div v-if="starterVisible" class="modal-mask" @click.self="starterVisible = false">
    <div class="modal modal-wide">
      <div class="modal-header">
        <span>启动本机助手</span>
        <button class="btn-link" @click="starterVisible = false">×</button>
      </div>
      <div class="modal-body">
        <p class="agent-modal-lead">
          真机定位与运行需要在<strong>你当前这台电脑</strong>启动助手（浏览器无法替你在本机启动进程）。
          任选一种方式，启动后回到此页点「重新检测」。
        </p>
        <ol class="agent-steps">
          <li>USB 连接 Android 手机，开启 USB 调试</li>
          <li>Mac 可双击下载的「启动本机助手.command」；Windows 双击 .bat</li>
          <li>或复制下方命令到终端执行（首次会自动从服务器下载组件）</li>
        </ol>
        <div class="agent-cmd-box">
          <code>{{ bootstrapCmd }}</code>
          <button class="btn btn-sm" @click="copyCmd">{{ copied ? '已复制' : '复制命令' }}</button>
        </div>
        <div class="agent-download-row">
          <button v-if="osHint !== 'windows'" class="btn" @click="downloadMac">
            下载 Mac 启动器 (.command)
          </button>
          <button v-if="osHint === 'windows'" class="btn" @click="downloadWin">
            下载 Windows 启动器 (.bat)
          </button>
          <button v-else class="btn" @click="downloadWin">Windows 启动器</button>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn" @click="starterVisible = false">关闭</button>
        <button class="btn btn-primary" @click="checkAndClose">我已启动，重新检测</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { locatorAgentApi } from '../api'
import { message } from '../utils/message'
import {
  bootstrapCommand,
  copyBootstrapCommand,
  detectOsHint,
  downloadMacStarter,
  downloadWindowsStarter,
} from '../utils/locatorAgentBootstrap'

const agentStatus = ref(null)
const agentChecked = ref(false)
const checking = ref(false)
const starterVisible = ref(false)
const copied = ref(false)
const bootstrapCmd = bootstrapCommand()
const osHint = detectOsHint()

let pollTimer = null

const agentReady = computed(() => Boolean(agentStatus.value?.connected))

const statusTitle = computed(() => {
  if (!agentChecked.value) return '本机助手'
  return agentReady.value ? '本机助手已就绪' : '本机助手未连接'
})

async function checkAgent() {
  checking.value = true
  try {
    agentStatus.value = await locatorAgentApi.status()
  } catch {
    agentStatus.value = {
      connected: false,
      message: '无法连接 127.0.0.1:8765，请先一键启动本机助手',
    }
  } finally {
    agentChecked.value = true
    checking.value = false
  }
}

function openStarter() {
  copied.value = false
  starterVisible.value = true
}

async function copyCmd() {
  await copyBootstrapCommand()
  copied.value = true
  message.success('已复制到剪贴板')
}

function downloadMac() {
  downloadMacStarter()
  message.success('已下载，双击「启动本机助手.command」即可')
}

function downloadWin() {
  downloadWindowsStarter()
  message.success('已下载，双击 bat 文件即可')
}

async function checkAndClose() {
  await checkAgent()
  if (agentReady.value) {
    starterVisible.value = false
    message.success('本机助手已就绪，可以定位与运行')
  } else {
    message.error(agentStatus.value?.message || '仍未检测到助手，请确认终端窗口未关闭')
  }
}

onMounted(() => {
  checkAgent()
  pollTimer = window.setInterval(() => {
    if (!starterVisible.value) checkAgent()
  }, 8000)
})

onUnmounted(() => {
  if (pollTimer) window.clearInterval(pollTimer)
})

defineExpose({ checkAgent, agentReady })
</script>

<style scoped>
.agent-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 12px 16px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-light);
  background: #fffbeb;
}

.agent-bar.ready {
  background: #f0fdf4;
  border-color: #bbf7d0;
}

.agent-bar.error {
  background: #fef2f2;
  border-color: #fecaca;
}

.agent-bar-main {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.agent-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #f59e0b;
  flex-shrink: 0;
}

.agent-bar.ready .agent-dot {
  background: #22c55e;
}

.agent-bar.error .agent-dot {
  background: #ef4444;
}

.agent-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.agent-text strong {
  font-size: 14px;
}

.agent-sub {
  font-size: 12px;
  color: var(--muted);
}

.agent-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 13px;
}

.agent-modal-lead {
  margin: 0 0 12px;
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-secondary);
}

.agent-steps {
  margin: 0 0 16px;
  padding-left: 20px;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.7;
}

.agent-cmd-box {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  background: var(--bg);
  border: 1px solid var(--border-light);
  border-radius: var(--radius);
  margin-bottom: 12px;
}

.agent-cmd-box code {
  flex: 1;
  font-size: 12px;
  word-break: break-all;
  line-height: 1.5;
}

.agent-download-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.modal-wide {
  width: min(560px, 92vw);
}
</style>
