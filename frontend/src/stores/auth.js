import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isAdmin = computed(() => user.value?.role === 'admin')
  const canEdit = computed(
    () => isAdmin.value || user.value?.permission === 'edit'
  )
  const isLoggedIn = computed(() => !!token.value)

  async function login(username, password) {
    const { data } = await authApi.login(username, password)
    token.value = data.access_token
    localStorage.setItem('token', data.access_token)
    await fetchMe()
  }

  async function fetchMe() {
    if (!token.value) return
    const { data } = await authApi.me()
    user.value = data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  return { user, token, isAdmin, canEdit, isLoggedIn, login, fetchMe, logout }
})
