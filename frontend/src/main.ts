import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

import { useAuthStore } from '@/stores/auth'

const app = createApp(App)
const pinia = createPinia()

// Pinia harus dipasang sebelum Vue Router
app.use(pinia)

const auth = useAuthStore(pinia)

// Menangani token yang ditolak oleh backend
window.addEventListener('auth:unauthorized', () => {
  auth.logout()

  void router.replace({
    name: 'login',
    query: {
      expired: 'true',
    },
  })
})

app.use(router)

router.isReady().then(() => {
  app.mount('#app')
})