<template>
  <div class="login-page">
    <div class="login-bg" aria-hidden="true"></div>
    <div class="login-stage">
      <div class="login-bg-inner">
        <h1>测试统筹平台</h1>
        <p>面向海外光伏业务的测试协作中枢，统一管理项目进度、文档与平台环境。</p>
        <ul class="login-bg-features">
          <li>项目全生命周期测试跟踪</li>
          <li>文档与平台帐号一站式查阅</li>
          <li>管理员与组员权限清晰分离</li>
        </ul>
      </div>
      <section class="login-panel">
        <div class="card login-card">
          <h2>欢迎回来</h2>
          <p class="login-sub">Solavita 测试协作平台</p>
          <form @submit.prevent="onSubmit">
          <div class="form-row">
            <label>用户名</label>
            <input v-model="form.username" class="input" placeholder="请输入用户名" required />
          </div>
          <div class="form-row">
            <label>密码</label>
            <input
              v-model="form.password"
              type="password"
              class="input"
              placeholder="请输入密码"
              required
            />
          </div>
          <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 8px" :disabled="loading">
            {{ loading ? '登录中...' : '登 录' }}
          </button>
          </form>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { message } from '../utils/message'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

async function onSubmit() {
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    message.success('登录成功')
    router.push('/dashboard')
  } finally {
    loading.value = false
  }
}
</script>
