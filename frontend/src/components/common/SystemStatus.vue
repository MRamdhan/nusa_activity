
<script setup lang="ts">
import { ref, onMounted } from 'vue'

import {
  Server,
  Database,
  RefreshCw,
  CheckCircle2,
  XCircle,
} from 'lucide-vue-next'

import { healthService } from '@/services/health.service'

type Status = 'checking' | 'online' | 'offline'

const backendStatus = ref<Status>('checking')
const databaseStatus = ref<Status>('checking')
const loading = ref(false)

async function checkSystem() {
  loading.value = true

  backendStatus.value = 'checking'
  databaseStatus.value = 'checking'

  const results = await Promise.allSettled([
    healthService.checkBackend(),
    healthService.checkDatabase(),
  ])

  backendStatus.value =
    results[0].status === 'fulfilled' &&
    results[0].value.status === 'ok'
      ? 'online'
      : 'offline'

  databaseStatus.value =
    results[1].status === 'fulfilled' &&
    results[1].value.status === 'ok'
      ? 'online'
      : 'offline'

  loading.value = false
}

function getStatusLabel(status: Status) {
  if (status === 'online') return 'Connected'
  if (status === 'offline') return 'Disconnected'

  return 'Checking...'
}

onMounted(checkSystem)
</script>

<template>
  <section
    class="rounded-2xl border border-slate-200
           bg-white p-6 shadow-sm"
  >
    <div class="mb-6 flex items-center justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">
          System Status
        </h2>

        <p class="mt-1 text-sm text-slate-500">
          Monitoring koneksi aplikasi
        </p>
      </div>

      <button
        :disabled="loading"
        class="rounded-lg border border-slate-200
               p-2 hover:bg-slate-50
               disabled:opacity-50"
        aria-label="Periksa ulang koneksi"
        @click="checkSystem"
      >
        <RefreshCw
          :size="18"
          :class="{ 'animate-spin': loading }"
        />
      </button>
    </div>

    <div class="space-y-4">
      <!-- Backend Status -->
      <div
        class="flex items-center justify-between
               rounded-xl bg-slate-50 p-4"
      >
        <div class="flex items-center gap-3">
          <Server class="text-blue-600" :size="22" />

          <div>
            <p class="text-sm font-semibold">
              FastAPI Backend
            </p>

            <p class="text-xs text-slate-500">
              Python REST API
            </p>
          </div>
        </div>

        <div
          class="flex items-center gap-2 text-xs font-medium"
          :class="{
            'text-emerald-600': backendStatus === 'online',
            'text-red-600': backendStatus === 'offline',
            'text-slate-500': backendStatus === 'checking',
          }"
        >
          <CheckCircle2
            v-if="backendStatus === 'online'"
            :size="16"
          />

          <XCircle
            v-else-if="backendStatus === 'offline'"
            :size="16"
          />

          {{ getStatusLabel(backendStatus) }}
        </div>
      </div>

      <!-- Database Status -->
      <div
        class="flex items-center justify-between
               rounded-xl bg-slate-50 p-4"
      >
        <div class="flex items-center gap-3">
          <Database class="text-blue-600" :size="22" />

          <div>
            <p class="text-sm font-semibold">
              MySQL Database
            </p>

            <p class="text-xs text-slate-500">
              Database connection
            </p>
          </div>
        </div>

        <div
          class="flex items-center gap-2 text-xs font-medium"
          :class="{
            'text-emerald-600': databaseStatus === 'online',
            'text-red-600': databaseStatus === 'offline',
            'text-slate-500': databaseStatus === 'checking',
          }"
        >
          <CheckCircle2
            v-if="databaseStatus === 'online'"
            :size="16"
          />

          <XCircle
            v-else-if="databaseStatus === 'offline'"
            :size="16"
          />

          {{ getStatusLabel(databaseStatus) }}
        </div>
      </div>
    </div>
  </section>
</template>
