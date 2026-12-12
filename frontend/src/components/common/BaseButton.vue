
<script setup lang="ts">
import { LoaderCircle } from 'lucide-vue-next'

withDefaults(
  defineProps<{
    type?: 'button' | 'submit' | 'reset'
    variant?: 'primary' | 'secondary' | 'danger'
    loading?: boolean
    disabled?: boolean
    fullWidth?: boolean
  }>(),
  {
    type: 'button',
    variant: 'primary',
    loading: false,
    disabled: false,
    fullWidth: false,
  },
)
</script>

<template>
  <button
    :type="type"
    :disabled="disabled || loading"
    :aria-busy="loading"
    class="inline-flex items-center justify-center
           gap-2 rounded-xl px-5 py-3
           text-sm font-semibold transition
           disabled:cursor-not-allowed
           disabled:opacity-60"
    :class="[
      fullWidth ? 'w-full' : '',

      variant === 'primary'
        ? 'bg-primary-600 text-white hover:bg-primary-700'
        : '',

      variant === 'secondary'
        ? 'border border-slate-300 bg-white text-slate-700 hover:bg-slate-50'
        : '',

      variant === 'danger'
        ? 'bg-red-600 text-white hover:bg-red-700'
        : '',
    ]"
  >
    <LoaderCircle
      v-if="loading"
      :size="18"
      class="animate-spin"
    />

    <slot />
  </button>
</template>