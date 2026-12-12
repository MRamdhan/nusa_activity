<script setup lang="ts">
import {
  CalendarDays,
  Search,
  Sparkles,
  Bookmark,
} from 'lucide-vue-next'

import DashboardLayout from '@/layouts/DashboardLayout.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const features = [
  {
    title: 'Jelajahi kegiatan',
    description: 'Temukan berbagai kegiatan mahasiswa.',
    icon: CalendarDays,
  },
  {
    title: 'Semantic Search',
    description: 'Cari kegiatan berdasarkan makna dan minat.',
    icon: Search,
  },
  {
    title: 'AI Assistant',
    description: 'Dapatkan bantuan informasi kegiatan melalui AI.',
    icon: Sparkles,
  },
  {
    title: 'Kegiatan favorit',
    description: 'Simpan kegiatan yang menarik bagi Anda.',
    icon: Bookmark,
  },
]
</script>

<template>
  <DashboardLayout
    :title="`Selamat datang, ${auth.user?.name ?? 'Mahasiswa'}!`"
    description="Temukan kegiatan mahasiswa dan kembangkan potensi Anda bersama NusaActivity."
  >
    <h3 class="mb-5 text-lg font-semibold text-slate-900">
      Fitur mahasiswa
    </h3>

    <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
      <article
        v-for="feature in features"
        :key="feature.title"
        class="rounded-2xl border border-slate-200
               bg-white p-6"
      >
        <div
          class="mb-5 flex h-12 w-12 items-center
                 justify-center rounded-xl
                 bg-primary-100 text-primary-600"
        >
          <component :is="feature.icon" :size="24" />
        </div>

        <h4 class="font-semibold text-slate-900">
          {{ feature.title }}
        </h4>

        <p class="mt-2 text-sm leading-relaxed text-slate-500">
          {{ feature.description }}
        </p>

        <span
          class="mt-5 inline-flex rounded-full
                 bg-slate-100 px-3 py-1
                 text-xs text-slate-500"
        >
          Dalam pengembangan
        </span>
      </article>
    </div>
  </DashboardLayout>
</template>