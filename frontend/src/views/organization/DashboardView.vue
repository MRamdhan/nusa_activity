<script setup lang="ts">
import {
  CalendarPlus,
  CalendarDays,
  Users,
  ChartColumn,
} from 'lucide-vue-next'

import DashboardLayout from '@/layouts/DashboardLayout.vue'

const features = [
  {
    title: 'Buat kegiatan',
    description: 'Tambahkan informasi kegiatan mahasiswa.',
    icon: CalendarPlus,
  },
  {
    title: 'Kelola kegiatan',
    description: 'Kelola kegiatan yang dibuat organisasi.',
    icon: CalendarDays,
  },
  {
    title: 'Kelola peserta',
    description: 'Lihat dan kelola pendaftaran peserta.',
    icon: Users,
  },
  {
    title: 'Laporan kegiatan',
    description: 'Pantau laporan dan statistik kegiatan.',
    icon: ChartColumn,
  },
]
</script>

<template>
  <DashboardLayout
    title="Dashboard Organisasi"
    description="Kelola kegiatan, peserta, dan publikasi organisasi mahasiswa dalam satu platform."
  >
    <h3 class="mb-5 text-lg font-semibold text-slate-900">
      Fitur organisasi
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