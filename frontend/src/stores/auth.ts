import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { authService } from '@/services/auth.service'
import { authStorage } from '@/utils/auth-storage'
import { getApiError } from '@/utils/api-error'

import type {
  User,
  LoginRequest,
  RegisterRequest,
} from '@/types/auth'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)

  const token = ref<string | null>(
    authStorage.getToken(),
  )

  const loading = ref(false)
  const error = ref<string | null>(null)
  const initialized = ref(false)

  // Getters
  const isAuthenticated = computed(() => {
    return Boolean(token.value && user.value)
  })

  const role = computed(() => {
    return user.value?.role ?? null
  })

  const isStudent = computed(() => {
    return role.value === 'student'
  })

  const isOrganization = computed(() => {
    return role.value === 'organization'
  })

  const isAdmin = computed(() => {
    return role.value === 'admin'
  })

  const dashboardPath = computed(() => {
    switch (role.value) {
      case 'student':
        return '/student/dashboard'

      case 'organization':
        return '/organization/dashboard'

      case 'admin':
        return '/admin/dashboard'

      default:
        return '/login'
    }
  })

  // Actions
  function clearError() {
    error.value = null
  }

  function logout() {
    authStorage.removeToken()

    token.value = null
    user.value = null
    error.value = null
  }

  async function login(
    data: LoginRequest,
  ): Promise<boolean> {
    loading.value = true
    error.value = null

    try {
      const response = await authService.login(data)

      token.value = response.access_token
      user.value = response.user

      authStorage.setToken(response.access_token)

      initialized.value = true

      return true
    } catch (err) {
      error.value = getApiError(err)

      return false
    } finally {
      loading.value = false
    }
  }

  async function register(
    data: RegisterRequest,
  ): Promise<boolean> {
    loading.value = true
    error.value = null

    try {
      await authService.register(data)

      return true
    } catch (err) {
      error.value = getApiError(err)

      return false
    } finally {
      loading.value = false
    }
  }

  async function fetchUser(): Promise<void> {
    if (!token.value) {
      return
    }

    user.value = await authService.getCurrentUser()
  }

  async function initialize(): Promise<void> {
    if (initialized.value) {
      return
    }

    try {
      if (token.value) {
        await fetchUser()
      }
    } catch {
      logout()
    } finally {
      initialized.value = true
    }
  }

  return {
    // State
    user,
    token,
    loading,
    error,
    initialized,

    // Getters
    isAuthenticated,
    role,
    isStudent,
    isOrganization,
    isAdmin,
    dashboardPath,

    // Actions
    clearError,
    login,
    register,
    logout,
    fetchUser,
    initialize,
  }
})