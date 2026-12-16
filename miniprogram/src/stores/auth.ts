import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { TOKEN_KEY, USER_KEY } from '@/config'
import { storage } from '@/utils/storage'
import { authApi, userApi } from '@/api'

export interface User {
  id: string
  username: string
  nickname?: string
  avatar?: string
  email?: string
  role?: 'USER' | 'SELLER' | 'ADMIN'
  [key: string]: unknown
}

interface LoginData {
  token: string
  user: User
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>(storage.get<string>(TOKEN_KEY) || '')
  const user = ref<User | null>(storage.get<User>(USER_KEY))

  const isLoggedIn = computed(() => Boolean(token.value))
  const isAdmin = computed(() => user.value?.role === 'ADMIN')
  const isSeller = computed(() => user.value?.role === 'SELLER')

  function persist(nextToken: string, nextUser: User) {
    token.value = nextToken
    user.value = nextUser
    storage.set(TOKEN_KEY, nextToken)
    storage.set(USER_KEY, nextUser)
  }

  async function login(username: string, password: string): Promise<User> {
    const data = await authApi.login({ username, password })
    persist(data.token, data.user)
    return data.user
  }

  async function register(payload: {
    username: string
    password: string
    nickname?: string
    email?: string
  }): Promise<User> {
    const data = await authApi.register(payload)
    persist(data.token, data.user)
    return data.user
  }

  async function refreshProfile() {
    if (!token.value) return
    try {
      const profile = await userApi.profile()
      // 后端返回格式可能是 { user: {...} }，取一下
      const u = (profile as any)?.user ?? profile
      user.value = u
      storage.set(USER_KEY, u)
    } catch {
      logout()
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    storage.remove(TOKEN_KEY)
    storage.remove(USER_KEY)
  }

  return { token, user, isLoggedIn, isAdmin, isSeller, login, register, refreshProfile, logout }
})
