<script setup lang="ts">
import { reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { UserPlus, AlertCircle } from 'lucide-vue-next'

import AuthLayout from '@/layouts/AuthLayout.vue'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseButton from '@/components/common/BaseButton.vue'

import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const form = reactive({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const errors = reactive({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
})

function validateForm(): boolean {
  errors.name = ''
  errors.email = ''
  errors.password = ''
  errors.confirmPassword = ''

  if (form.name.trim().length < 3) {
    errors.name = 'Nama minimal 3 karakter.'
  } else if (form.name.trim().length > 150) {
    errors.name = 'Nama maksimal 150 karakter.'
  }

  if (!form.email.trim()) {
    errors.email = 'Email wajib diisi.'
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    errors.email = 'Format email tidak valid.'
  } else if (form.email.trim().length > 255) {
    errors.email = 'Email maksimal 255 karakter.'
  }

  if (form.password.length < 8) {
    errors.password = 'Password minimal 8 karakter.'
  } else if (form.password.length > 128) {
    errors.password = 'Password maksimal 128 karakter.'
  }

  if (!form.confirmPassword) {
    errors.confirmPassword = 'Konfirmasi password wajib diisi.'
  } else if (form.password !== form.confirmPassword) {
    errors.confirmPassword = 'Konfirmasi password tidak sesuai.'
  }

  return !Object.values(errors).some(Boolean)
}

async function handleRegister() {
  auth.clearError()

  if (!validateForm()) {
    return
  }

  const success = await auth.register({
    name: form.name.trim(),
    email: form.email.trim().toLowerCase(),
    password: form.password,
  })

  if (success) {
    await router.replace({
      path: '/login',
      query: {
        registered: 'true',
      },
    })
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
        <UserPlus :size="28" />
      </div>

      <h2 class="text-3xl font-bold tracking-tight text-slate-900">
        Buat akun mahasiswa
      </h2>

      <p class="mt-3 text-sm leading-relaxed text-slate-500">
        Bergabunglah dengan NusaActivity dan temukan kegiatan
        yang sesuai dengan minat Anda.
      </p>
    </div>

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
      @submit.prevent="handleRegister"
    >
      <BaseInput
        v-model="form.name"
        label="Nama lengkap"
        placeholder="Masukkan nama lengkap"
        autocomplete="name"
        :error="errors.name"
        :disabled="auth.loading"
        required
      />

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
        placeholder="Minimal 8 karakter"
        autocomplete="new-password"
        :error="errors.password"
        :disabled="auth.loading"
        required
      />

      <BaseInput
        v-model="form.confirmPassword"
        label="Konfirmasi password"
        type="password"
        placeholder="Masukkan kembali password"
        autocomplete="new-password"
        :error="errors.confirmPassword"
        :disabled="auth.loading"
        required
      />

      <BaseButton
        type="submit"
        :loading="auth.loading"
        full-width
      >
        {{ auth.loading ? 'Mendaftarkan...' : 'Daftar sekarang' }}
      </BaseButton>
    </form>

    <p class="mt-8 text-center text-sm text-slate-500">
      Sudah memiliki akun?

      <RouterLink
        to="/login"
        class="font-semibold text-primary-600
               hover:text-primary-700 hover:underline"
      >
        Masuk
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