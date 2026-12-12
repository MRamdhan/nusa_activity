<script setup lang="ts">
import { FileQuestion } from 'lucide-vue-next'
</script>

<template>
  <main
    class="flex min-h-screen items-center
           justify-center bg-slate-50 p-6"
  >
    <div class="max-w-md text-center">
      <FileQuestion
        :size="64"
        class="mx-auto mb-6 text-primary-600"
      />

      <h1 class="text-6xl font-bold text-slate-900">
        404
      </h1>

      <h2 class="mt-4 text-2xl font-semibold">
        Halaman tidak ditemukan
      </h2>

      <p class="mt-4 text-sm leading-relaxed text-slate-500">
        Halaman yang Anda cari tidak tersedia atau telah dipindahkan.
      </p>

      <RouterLink
        to="/"
        class="mt-8 inline-flex rounded-xl
               bg-primary-600 px-6 py-3
               text-sm font-semibold text-white"
      >
        Kembali ke beranda
      </RouterLink>
    </div>
  </main>
</template>