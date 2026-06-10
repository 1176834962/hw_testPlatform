<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-title">测试统筹平台</div>
      </div>

      <div class="sidebar-scroll">
        <nav class="sidebar-nav">
          <div class="nav-section-label"></div>
          <router-link
            v-for="item in mainMenus"
            :key="item.path"
            :to="item.path"
            class="nav-item"
          >
            <NavIcon :name="item.icon" />
            <span class="nav-label">{{ item.label }}</span>
            <span v-if="item.placeholder" class="nav-badge">Soon</span>
          </router-link>
        </nav>
      </div>

      <div class="sidebar-footer">
        <div class="user-block">
          <div class="user-avatar">{{ avatarLetter }}</div>
          <div class="user-meta">
            <span class="user-name">{{ auth.user?.display_name || auth.user?.username }}</span>
            <span class="user-role">
              <span class="role-dot" :class="roleDotClass"></span>
              {{ roleLabel }}
            </span>
          </div>
        </div>
        <router-link v-if="auth.isAdmin" to="/users" class="footer-nav-item">
          <NavIcon name="users" />
          <span>组员管理</span>
        </router-link>
        <button type="button" class="sidebar-logout" @click="onLogout">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9" />
          </svg>
          退出登录
        </button>
      </div>
    </aside>

    <div class="main-area">
      <header class="top-bar">
        <div class="page-head">
          <h1 class="page-title">{{ pageTitle }}</h1>
          <p v-if="pageDesc" class="page-desc">{{ pageDesc }}</p>
        </div>
      </header>

      <main class="main-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import NavIcon from '../components/NavIcon.vue'
import { getRoleBadgeText } from '../constants/roles'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const mainMenus = [
  { path: '/dashboard', label: '数据看板', icon: 'dashboard' },
  { path: '/requirements', label: '项目管理', icon: 'project' },
  { path: '/documents', label: '文档管理', icon: 'doc' },
  { path: '/retrospective', label: '月度复盘', icon: 'review' },
  { path: '/platforms', label: '平台链接与帐号', icon: 'link' },
  { path: '/automation', label: '自动化', icon: 'auto' },
]

const pageMeta = {
  '/dashboard': { title: '数据看板', desc: '测试中项目禅道统计，以及待提测、延期需求' },
  '/requirements': { title: '项目管理', desc: '海外光伏需求进度与关键时间节点' },
  '/documents': { title: '文档管理', desc: '测试规范、映射表等常用文档' },
  '/retrospective': { title: '月度复盘', desc: '每月复盘会：规模、线上问题、待办事项' },
  '/platforms': { title: '平台链接与帐号', desc: '各业务平台环境地址与登录信息' },
  '/automation': { title: '自动化', desc: '自动化项目与元素定位管理' },
  '/users': { title: '组员管理', desc: '组员账号与查看/编辑权限' },
  '/statuses': { title: '进度配置', desc: '项目版本进度状态维护' },
}

const pageTitle = computed(() => pageMeta[route.path]?.title || route.meta?.title || '')
const pageDesc = computed(() => pageMeta[route.path]?.desc || '')

const avatarLetter = computed(() => {
  const n = auth.user?.display_name || auth.user?.username || '?'
  return n.charAt(0).toUpperCase()
})

const roleLabel = computed(() =>
  getRoleBadgeText(auth.user, auth.canEdit)
)

const roleDotClass = computed(() => {
  if (auth.isAdmin) return 'role-admin'
  return auth.canEdit ? 'role-edit' : 'role-view'
})

function onLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.app-layout {
  display: flex;
  min-height: 100vh;
  background: var(--bg);
}

.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 260px;
  height: 100vh;
  height: 100dvh;
  background: linear-gradient(180deg, var(--sidebar-from) 0%, var(--sidebar-to) 100%);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-right: 1px solid rgba(0, 168, 150, 0.2);
}

.sidebar::before {
  content: '';
  position: absolute;
  top: 0;
  right: 0;
  width: 140px;
  height: 140px;
  background: radial-gradient(circle, rgba(102, 187, 106, 0.15) 0%, transparent 70%);
  pointer-events: none;
}

.sidebar-brand {
  padding: 22px 16px 18px;
  flex-shrink: 0;
  position: relative;
  z-index: 1;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.brand-title {
  font-weight: 700;
  font-size: 17px;
  color: #fff;
  letter-spacing: -0.02em;
  line-height: 1.3;
}

.brand-sub {
  margin-top: 6px;
  font-size: 12px;
  font-weight: 500;
}

.brand-solavita {
  color: var(--brand-teal);
}

.brand-dot {
  color: rgba(255, 255, 255, 0.4);
  margin: 0 4px;
}

.brand-business {
  color: var(--brand-green);
}

.sidebar-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 4px 10px 12px;
  position: relative;
  z-index: 1;
  scrollbar-width: thin;
  scrollbar-color: rgba(0, 168, 150, 0.35) transparent;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-section-label {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--brand-teal);
  opacity: 0.85;
  padding: 10px 12px 6px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 12px;
  border-radius: 10px;
  text-decoration: none;
  color: var(--sidebar-text);
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
}

.nav-item:hover {
  background: var(--sidebar-hover);
  color: #e2f0fa;
}

.nav-item.router-link-active {
  background: var(--sidebar-active);
  color: var(--sidebar-text-active);
  box-shadow: inset 3px 0 0 var(--brand-teal);
}

.nav-item.router-link-active :deep(.nav-icon) {
  color: var(--brand-teal);
}

.nav-label {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 6px;
  background: rgba(102, 187, 106, 0.2);
  color: #b9e6bb;
}

.sidebar-footer {
  flex-shrink: 0;
  padding: 14px 12px 18px;
  border-top: 1px solid rgba(0, 168, 150, 0.2);
  background: rgba(21, 58, 94, 0.55);
  box-shadow: 0 -8px 24px rgba(0, 0, 0, 0.15);
  position: relative;
  z-index: 1;
}

.user-block {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 10px 10px 4px;
  margin-bottom: 4px;
}

.footer-nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 6px 4px 10px;
  padding: 10px 12px;
  border-radius: 10px;
  text-decoration: none;
  color: #94a3b8;
  font-size: 13px;
  font-weight: 500;
  transition: all 0.2s ease;
}

.footer-nav-item:hover {
  background: var(--sidebar-hover);
  color: #ccfbf1;
}

.footer-nav-item.router-link-active {
  background: var(--sidebar-active);
  color: #fff;
}

.footer-nav-item :deep(.nav-icon) {
  width: 16px;
  height: 16px;
}

.user-avatar {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: var(--brand-gradient);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 2px solid rgba(255, 255, 255, 0.25);
}

.user-meta {
  min-width: 0;
  flex: 1;
}

.user-name {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-role {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  font-size: 12px;
  color: #94a3b8;
}

.role-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}
.role-dot.role-admin {
  background: var(--brand-teal);
  box-shadow: 0 0 8px rgba(0, 168, 150, 0.55);
}
.role-dot.role-edit {
  background: var(--brand-green);
}
.role-dot.role-view {
  background: #94a3b8;
}

.sidebar-logout {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 12px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.04);
  color: #cbd5e1;
  font-size: 13px;
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s ease;
}

.sidebar-logout:hover {
  background: rgba(220, 38, 38, 0.15);
  border-color: rgba(248, 113, 113, 0.35);
  color: #fca5a5;
}

.main-area {
  flex: 1;
  margin-left: 260px;
  min-width: 0;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
}

.top-bar {
  background: var(--card);
  border-bottom: 1px solid rgba(43, 108, 176, 0.12);
  padding: 20px 32px;
  flex-shrink: 0;
  position: relative;
}

.top-bar::after {
  content: '';
  position: absolute;
  left: 0;
  bottom: 0;
  width: 120px;
  height: 3px;
  background: var(--brand-gradient);
  border-radius: 0 3px 0 0;
}

.page-title {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--text);
}

.page-desc {
  margin: 6px 0 0;
  font-size: 13px;
  color: var(--muted);
  line-height: 1.5;
}

.main-content {
  flex: 1;
  padding: 24px 32px 40px;
  overflow: auto;
}
</style>
