
<script setup lang="ts">
import {
  GraduationCap,
  Search,
  Sparkles,
  CalendarDays,
} from 'lucide-vue-next'
</script>

<template>
  <main class="min-h-screen bg-slate-50">
    <div class="grid min-h-screen lg:grid-cols-2">

      <!-- Branding Section -->
      <section
        class="relative hidden flex-col justify-between
               overflow-hidden bg-primary-700
               p-12 text-white lg:flex xl:p-16"
      >
        <div
          class="pointer-events-none absolute
                 -right-32 -top-32 h-96 w-96
                 rounded-full border border-white/10"
        />

        <div
          class="pointer-events-none absolute
                 -bottom-32 -left-32 h-96 w-96
                 rounded-full bg-white/5"
        />

        <div class="relative flex items-center gap-4">
          <div
            class="flex h-14 w-14 items-center
                   justify-center rounded-2xl
                   bg-white/15"
          >
            <GraduationCap :size="30" />
          </div>

          <div>
            <h1 class="text-2xl font-bold">
              NusaActivity
            </h1>

            <p class="text-sm text-blue-100">
              Universitas Nusa Putra
            </p>
          </div>
        </div>

        <div class="relative max-w-lg">
          <div
            class="mb-6 inline-flex items-center gap-2
                   rounded-full bg-white/10
                   px-4 py-2 text-xs"
          >
            <Sparkles :size="16" />

            AI-Powered Student Activity Platform
          </div>

          <h2
            class="text-4xl font-bold leading-tight
                   xl:text-5xl"
          >
            Temukan kegiatan.
            Kembangkan potensimu.
          </h2>

          <p class="mt-6 leading-relaxed text-blue-100">
            Jelajahi berbagai kegiatan mahasiswa
            Universitas Nusa Putra dengan teknologi
            Semantic Search dan Generative AI.
          </p>

          <div class="mt-10 space-y-5">
            <div class="flex items-center gap-4">
              <Search :size="22" />

              <span class="text-sm">
                Pencarian kegiatan berdasarkan makna
              </span>
            </div>

            <div class="flex items-center gap-4">
              <CalendarDays :size="22" />

              <span class="text-sm">
                Informasi kegiatan dalam satu platform
              </span>
            </div>

            <div class="flex items-center gap-4">
              <Sparkles :size="22" />

              <span class="text-sm">
                Asisten AI untuk membantu mahasiswa
              </span>
            </div>
          </div>
        </div>

        <p class="relative text-xs text-blue-200">
          © {{ new Date().getFullYear() }}
          NusaActivity — Universitas Nusa Putra
        </p>
      </section>

      <!-- Authentication Form -->
      <section
        class="flex items-center justify-center
               px-6 py-12 sm:px-12"
      >
        <div class="w-full max-w-md">

          <!-- Mobile Branding -->
          <div
            class="mb-8 flex items-center gap-3 lg:hidden"
          >
            <div
              class="flex h-12 w-12 items-center
                     justify-center rounded-xl
                     bg-primary-600 text-white"
            >
              <GraduationCap :size="26" />
            </div>

            <div>
              <h1 class="text-xl font-bold">
                NusaActivity
              </h1>

              <p class="text-xs text-slate-500">
                Universitas Nusa Putra
              </p>
            </div>
          </div>

          <slot />

          <p
            class="mt-10 text-center text-xs
                   text-slate-400"
          >
            Sistem Informasi Kegiatan Mahasiswa
          </p>
        </div>
      </section>
    </div>
  </main>
</template>