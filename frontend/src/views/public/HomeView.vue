<script setup lang="ts">
import {
  GraduationCap,
  Search,
  Sparkles,
  CalendarDays,
} from 'lucide-vue-next'

import SystemStatus from '@/components/common/SystemStatus.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const features = [
  {
    title: 'Informasi kegiatan',
    description: 'Temukan informasi kegiatan mahasiswa dalam satu platform.',
    icon: CalendarDays,
  },
  {
    title: 'Semantic Search',
    description: 'Pencarian kegiatan berdasarkan makna, bukan hanya kata kunci.',
    icon: Search,
  },
  {
    title: 'Generative AI',
    description: 'Asisten cerdas untuk membantu menemukan informasi kegiatan.',
    icon: Sparkles,
  },
]
</script>

<template>
  <main class="min-h-screen bg-slate-50">
    <header class="border-b border-slate-200 bg-white">
      <div
        class="mx-auto flex max-w-7xl flex-wrap
               items-center justify-between
               gap-4 px-6 py-5"
      >
        <RouterLink to="/" class="flex items-center gap-3">
          <div
            class="flex h-11 w-11 items-center
                   justify-center rounded-xl
                   bg-primary-600 text-white"
          >
            <GraduationCap :size="25" />
          </div>

          <div>
            <h1 class="text-xl font-bold">
              Nusa<span class="text-primary-600">Activity</span>
            </h1>

            <p class="text-xs text-slate-500">
              Universitas Nusa Putra
            </p>
          </div>
        </RouterLink>

        <div class="flex items-center gap-3">
          <RouterLink
            v-if="auth.isAuthenticated"
            :to="auth.dashboardPath"
            class="rounded-xl bg-primary-600 px-5 py-3
                   text-sm font-semibold text-white"
          >
            Dashboard
          </RouterLink>

          <template v-else>
            <RouterLink
              to="/login"
              class="px-4 py-3 text-sm font-semibold
                     text-slate-700 hover:text-primary-600"
            >
              Masuk
            </RouterLink>

            <RouterLink
              to="/register"
              class="rounded-xl bg-primary-600 px-5 py-3
                     text-sm font-semibold text-white
                     hover:bg-primary-700"
            >
              Daftar
            </RouterLink>
          </template>
        </div>
      </div>
    </header>

    <section class="mx-auto max-w-7xl px-6 py-16">
      <div class="mx-auto max-w-3xl text-center">
        <span
          class="inline-flex items-center gap-2
                 rounded-full bg-primary-100
                 px-4 py-2 text-xs font-medium
                 text-primary-700"
        >
          <Sparkles :size="16" />

          AI-Powered Student Activity Platform
        </span>

        <h2
          class="mt-7 text-4xl font-bold
                 tracking-tight text-slate-900
                 md:text-6xl"
        >
          Temukan kegiatan.

          <span class="text-primary-600">
            Kembangkan potensimu.
          </span>
        </h2>

        <p class="mt-6 leading-relaxed text-slate-500">
          Sistem Informasi Kegiatan Mahasiswa Universitas Nusa Putra
          Menggunakan Semantic Search Berbasis Generative AI.
        </p>

        <RouterLink
          :to="auth.isAuthenticated ? auth.dashboardPath : '/register'"
          class="mt-8 inline-flex rounded-xl
                 bg-primary-600 px-7 py-4
                 text-sm font-semibold text-white
                 hover:bg-primary-700"
        >
          Mulai sekarang
        </RouterLink>
      </div>

      <div class="mt-16 grid gap-6 md:grid-cols-3">
        <article
          v-for="feature in features"
          :key="feature.title"
          class="rounded-2xl border border-slate-200
                 bg-white p-7"
        >
          <component
            :is="feature.icon"
            :size="30"
            class="mb-5 text-primary-600"
          />

          <h3 class="font-semibold text-slate-900">
            {{ feature.title }}
          </h3>

          <p class="mt-3 text-sm leading-relaxed text-slate-500">
            {{ feature.description }}
          </p>
        </article>
      </div>

      <div class="mx-auto mt-12 max-w-3xl">
        <SystemStatus />
      </div>
    </section>

    <footer class="py-8 text-center text-xs text-slate-400">
      © {{ new Date().getFullYear() }}
      NusaActivity — Universitas Nusa Putra
    </footer>
  </main>
</template>