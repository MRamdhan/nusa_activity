<script setup lang="ts">
import { reactive, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { LogIn, AlertCircle, CheckCircle2 } from 'lucide-vue-next'

import AuthLayout from '@/layouts/AuthLayout.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseButton from '@/components/common/BaseButton.vue'

import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const form = reactive({
  email: '',
  password: '',
})

const errors = reactive({
  email: '',
  password: '',
})

const registrationSuccess = computed(() => {
  return route.query.registered === 'true'
})

const sessionExpired = computed(() => {
  return route.query.expired === 'true'
})

function validateForm(): boolean {
  errors.email = ''
  errors.password = ''

  if (!form.email.trim()) {
    errors.email = 'Email wajib diisi.'
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    errors.email = 'Format email tidak valid.'
  }

  if (!form.password) {
    errors.password = 'Password wajib diisi.'
  }

  return !errors.email && !errors.password
}

async function handleLogin() {
  auth.clearError()

  if (!validateForm()) {
    return
  }

  const success = await auth.login({
    email: form.email.trim().toLowerCase(),
    password: form.password,
  })

  if (success) {
    await router.replace(auth.dashboardPath)
  }
}

onMounted(() => {
  auth.clearError()
})
</script>

<template>
  <AuthLayout>
    <div class="mb-8">
      <div
        class="mb-5 flex h-14 w-14 items-center
               justify-center rounded-2xl
               bg-primary-100 text-primary-600"
      >
        <LogIn :size="28" />
      </div>

      <h2 class="text-3xl font-bold tracking-tight text-slate-900">
        Selamat datang kembali
      </h2>

      <p class="mt-3 text-sm leading-relaxed text-slate-500">
        Masuk ke akun NusaActivity untuk menemukan dan mengikuti
        berbagai kegiatan mahasiswa.
      </p>
    </div>

    <!-- Registration Success -->
    <div
      v-if="registrationSuccess"
      role="status"
      class="mb-6 flex items-start gap-3 rounded-xl
             border border-green-200 bg-green-50
             p-4 text-sm text-green-700"
    >
      <CheckCircle2 :size="20" class="shrink-0" />

      <p>
        Registrasi berhasil. Silakan masuk menggunakan akun Anda.
      </p>
    </div>

    <!-- Session Expired -->
    <div
      v-if="sessionExpired"
      role="alert"
      class="mb-6 rounded-xl border border-amber-200
             bg-amber-50 p-4 text-sm text-amber-700"
    >
      Sesi Anda tidak valid atau telah berakhir.
      Silakan masuk kembali.
    </div>

    <!-- API Error -->
    <div
      v-if="auth.error"
      role="alert"
      class="mb-6 flex items-start gap-3 rounded-xl
             border border-red-200 bg-red-50
             p-4 text-sm text-red-700"
    >
      <AlertCircle :size="20" class="shrink-0" />

      <p>{{ auth.error }}</p>
    </div>

    <form
      class="space-y-5"
      novalidate
      @submit.prevent="handleLogin"
    >
      <BaseInput
        v-model="form.email"
        label="Alamat email"
        type="email"
        placeholder="Masukkan alamat email"
        autocomplete="email"
        :error="errors.email"
        :disabled="auth.loading"
        required
      />

      <BaseInput
        v-model="form.password"
        label="Password"
        type="password"
        placeholder="Masukkan password"
        autocomplete="current-password"
        :error="errors.password"
        :disabled="auth.loading"
        required
      />

      <BaseButton
        type="submit"
        :loading="auth.loading"
        full-width
      >
        {{ auth.loading ? 'Memproses...' : 'Masuk' }}
      </BaseButton>
    </form>

    <p class="mt-8 text-center text-sm text-slate-500">
      Belum memiliki akun?

      <RouterLink
        to="/register"
        class="font-semibold text-primary-600
               hover:text-primary-700 hover:underline"
      >
        Daftar sekarang
      </RouterLink>
    </p>

    <div class="mt-5 text-center">
      <RouterLink
        to="/"
        class="text-sm text-slate-500 hover:text-primary-600"
      >
        Kembali ke beranda
      </RouterLink>
    </div>
  </AuthLayout>
</template>