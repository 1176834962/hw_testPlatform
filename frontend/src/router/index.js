import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { public: true },
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '数据看板' },
      },
      {
        path: 'requirements',
        name: 'Requirements',
        component: () => import('../views/Requirements.vue'),
        meta: { title: '项目管理' },
      },
      {
        path: 'documents',
        name: 'Documents',
        component: () => import('../views/Documents.vue'),
        meta: { title: '文档管理' },
      },
      {
        path: 'platforms',
        name: 'Platforms',
        component: () => import('../views/Platforms.vue'),
        meta: { title: '平台链接与帐号' },
      },
      {
        path: 'automation',
        name: 'Automation',
        component: () => import('../views/Automation.vue'),
        meta: { title: '自动化' },
      },
      {
        path: 'automation/locators/:id',
        name: 'AutomationLocatorDetail',
        component: () => import('../views/AutomationLocatorDetail.vue'),
        meta: { title: '定位详情' },
      },
      {
        path: 'automation/projects/:id',
        name: 'AutomationProjectDetail',
        component: () => import('../views/AutomationProjectDetail.vue'),
        meta: { title: '自动化项目详情' },
      },
      {
        path: 'automation/runs/:id',
        name: 'AutomationRunDetail',
        component: () => import('../views/AutomationRunDetail.vue'),
        meta: { title: '运行详情' },
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/Users.vue'),
        meta: { admin: true, title: '组员管理' },
      },
      {
        path: 'statuses',
        name: 'Statuses',
        component: () => import('../views/StatusSettings.vue'),
        meta: { admin: true, title: '进度配置' },
      },
      {
        path: 'retrospective',
        name: 'Retrospective',
        component: () => import('../views/Retrospective.vue'),
        meta: { title: '月度复盘' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  if (to.meta.public) return true
  const auth = useAuthStore()
  if (!auth.token) return '/login'
  if (!auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.logout()
      return '/login'
    }
  }
  if (to.meta.admin && !auth.isAdmin) return '/dashboard'
  return true
})

export default router
