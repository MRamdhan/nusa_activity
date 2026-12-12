<script setup lang="ts">
import { ShieldAlert } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
</script>

<template>
  <main
    class="flex min-h-screen items-center
           justify-center bg-slate-50 p-6"
  >
    <div class="max-w-md text-center">
      <ShieldAlert
        :size="64"
        class="mx-auto mb-6 text-red-500"
      />

      <h1 class="text-6xl font-bold text-slate-900">
        403
      </h1>

      <h2 class="mt-4 text-2xl font-semibold">
        Akses ditolak
      </h2>

      <p class="mt-4 text-sm leading-relaxed text-slate-500">
        Anda tidak memiliki hak akses untuk membuka halaman ini.
      </p>

      <RouterLink
        :to="auth.isAuthenticated ? auth.dashboardPath : '/login'"
        class="mt-8 inline-flex rounded-xl
               bg-primary-600 px-6 py-3
               text-sm font-semibold text-white"
      >
        Kembali
      </RouterLink>
    </div>
  </main>
</template>