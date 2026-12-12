
<script setup lang="ts">
import { ref, computed, useId } from 'vue'
import { Eye, EyeOff } from 'lucide-vue-next'

const model = defineModel<string>({
  required: true,
})

const props = withDefaults(
  defineProps<{
    label: string
    type?: string
    placeholder?: string
    error?: string
    required?: boolean
    disabled?: boolean
    autocomplete?: string
  }>(),
  {
    type: 'text',
    placeholder: '',
    error: '',
    required: false,
    disabled: false,
    autocomplete: 'off',
  },
)

const inputId = useId()
const showPassword = ref(false)

const inputType = computed(() => {
  if (props.type === 'password') {
    return showPassword.value
      ? 'text'
      : 'password'
  }

  return props.type
})
</script>

<template>
  <div class="space-y-2">
    <label
      :for="inputId"
      class="block text-sm font-medium text-slate-700"
    >
      {{ label }}

      <span
        v-if="required"
        class="text-red-500"
      >
        *
      </span>
    </label>

    <div class="relative">
      <input
        :id="inputId"
        v-model="model"
        :type="inputType"
        :placeholder="placeholder"
        :required="required"
        :disabled="disabled"
        :autocomplete="autocomplete"
        :aria-invalid="Boolean(error)"
        :aria-describedby="
          error ? `${inputId}-error` : undefined
        "
        class="w-full rounded-xl border bg-white
               px-4 py-3 text-sm text-slate-900
               outline-none transition
               placeholder:text-slate-400
               disabled:cursor-not-allowed
               disabled:bg-slate-100"
        :class="[
          error
            ? 'border-red-500 focus:ring-2 focus:ring-red-100'
            : 'border-slate-300 focus:border-primary-500 focus:ring-2 focus:ring-primary-100',
          type === 'password' ? 'pr-12' : '',
        ]"
      />

      <button
        v-if="type === 'password'"
        type="button"
        :disabled="disabled"
        :aria-label="
          showPassword
            ? 'Sembunyikan password'
            : 'Tampilkan password'
        "
        class="absolute inset-y-0 right-0
               flex items-center px-4
               text-slate-400 hover:text-slate-700"
        @click="showPassword = !showPassword"
      >
        <EyeOff
          v-if="showPassword"
          :size="18"
        />

        <Eye
          v-else
          :size="18"
        />
      </button>
    </div>

    <p
      v-if="error"
      :id="`${inputId}-error`"
      class="text-xs text-red-600"
    >
      {{ error }}
    </p>
  </div>
</template>