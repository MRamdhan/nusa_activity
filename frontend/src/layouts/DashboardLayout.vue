<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import {
  GraduationCap,
  LayoutDashboard,
  LogOut,
  UserCircle,
} from 'lucide-vue-next'

import { useAuthStore } from '@/stores/auth'

defineProps<{
  title: string
  description: string
}>()

const router = useRouter()
const auth = useAuthStore()

const roleLabel = computed(() => {
  switch (auth.role) {
    case 'student':
      return 'Mahasiswa'

    case 'organization':
      return 'Organisasi'

    case 'admin':
      return 'Administrator'

    default:
      return 'Pengguna'
  }
})

async function handleLogout() {
  auth.logout()

  await router.replace('/login')
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <!-- Header -->
    <header class="border-b border-slate-200 bg-white">
      <div
        class="mx-auto flex max-w-7xl flex-wrap
               items-center justify-between gap-4
               px-5 py-4 lg:px-8"
      >
        <RouterLink
          :to="auth.dashboardPath"
          class="flex items-center gap-3"
        >
          <div
            class="flex h-11 w-11 items-center
                   justify-center rounded-xl
                   bg-primary-600 text-white"
          >
            <GraduationCap :size="25" />
          </div>

          <div>
            <h1 class="text-lg font-bold text-slate-900">
              NusaActivity
            </h1>

            <p class="text-xs text-slate-500">
              Universitas Nusa Putra
            </p>
          </div>
        </RouterLink>

        <div class="flex items-center gap-4">
          <div class="hidden text-right sm:block">
            <p class="text-sm font-semibold text-slate-800">
              {{ auth.user?.name }}
            </p>

            <p class="text-xs text-slate-500">
              {{ roleLabel }}
            </p>
          </div>

          <button
            type="button"
            class="flex items-center gap-2 rounded-xl
                   border border-red-200 bg-red-50
                   px-4 py-2 text-sm font-medium
                   text-red-600 hover:bg-red-100"
            @click="handleLogout"
          >
            <LogOut :size="17" />

            Keluar
          </button>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="mx-auto max-w-7xl px-5 py-8 lg:px-8">
      <div
        class="mb-8 rounded-2xl bg-primary-700
               p-6 text-white md:p-8"
      >
        <div class="mb-4 flex items-center gap-2 text-blue-100">
          <LayoutDashboard :size="18" />

          <span class="text-sm">
            {{ roleLabel }}
          </span>
        </div>

        <h2 class="text-2xl font-bold md:text-3xl">
          {{ title }}
        </h2>

        <p class="mt-3 text-sm leading-relaxed text-blue-100">
          {{ description }}
        </p>
      </div>

      <!-- User Information -->
      <div
        class="mb-8 rounded-2xl border
               border-slate-200 bg-white p-6"
      >
        <div class="mb-5 flex items-center gap-3">
          <UserCircle :size="24" class="text-primary-600" />

          <h3 class="font-semibold text-slate-900">
            Informasi akun
          </h3>
        </div>

        <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <p class="text-xs text-slate-500">Nama lengkap</p>

            <p class="mt-1 break-words text-sm font-medium">
              {{ auth.user?.name }}
            </p>
          </div>

          <div>
            <p class="text-xs text-slate-500">Email</p>

            <p class="mt-1 break-all text-sm font-medium">
              {{ auth.user?.email }}
            </p>
          </div>

          <div>
            <p class="text-xs text-slate-500">Role</p>

            <p class="mt-1 text-sm font-medium">
              {{ roleLabel }}
            </p>
          </div>

          <div>
            <p class="text-xs text-slate-500">Status akun</p>

            <span
              class="mt-1 inline-flex rounded-full
                     bg-green-100 px-3 py-1
                     text-xs font-medium text-green-700"
            >
              {{ auth.user?.is_active ? 'Aktif' : 'Tidak aktif' }}
            </span>
          </div>
        </div>
      </div>

      <slot />
    </main>

    <footer class="py-6 text-center text-xs text-slate-400">
      © {{ new Date().getFullYear() }}
      NusaActivity — Universitas Nusa Putra
    </footer>
  </div>
</template>