import {
  createRouter,
  createWebHistory,
} from 'vue-router'

import { useAuthStore } from '@/stores/auth'

import type { UserRole } from '@/types/auth'

declare module 'vue-router' {
  interface RouteMeta {
    title?: string
    requiresAuth?: boolean
    guestOnly?: boolean
    roles?: UserRole[]
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/public/HomeView.vue'),
      meta: {
        title: 'Beranda',
      },
    },

    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/auth/LoginView.vue'),
      meta: {
        title: 'Masuk',
        guestOnly: true,
      },
    },

    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/auth/RegisterView.vue'),
      meta: {
        title: 'Daftar',
        guestOnly: true,
      },
    },

    {
      path: '/student/dashboard',
      name: 'student-dashboard',
      component: () =>
        import('@/views/student/DashboardView.vue'),
      meta: {
        title: 'Dashboard Mahasiswa',
        requiresAuth: true,
        roles: ['student'],
      },
    },

    {
      path: '/organization/dashboard',
      name: 'organization-dashboard',
      component: () =>
        import('@/views/organization/DashboardView.vue'),
      meta: {
        title: 'Dashboard Organisasi',
        requiresAuth: true,
        roles: ['organization'],
      },
    },

    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: () =>
        import('@/views/admin/DashboardView.vue'),
      meta: {
        title: 'Dashboard Administrator',
        requiresAuth: true,
        roles: ['admin'],
      },
    },

    {
      path: '/403',
      name: 'forbidden',
      component: () =>
        import('@/views/public/ForbiddenView.vue'),
      meta: {
        title: 'Akses Ditolak',
      },
    },

    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () =>
        import('@/views/public/NotFoundView.vue'),
      meta: {
        title: 'Halaman Tidak Ditemukan',
      },
    },
  ],

  scrollBehavior() {
    return {
      top: 0,
    }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  // Memulihkan sesi ketika halaman di-refresh
  await auth.initialize()

  // Halaman privat membutuhkan autentikasi
  if (
    to.meta.requiresAuth &&
    !auth.isAuthenticated
  ) {
    return {
      name: 'login',
    }
  }

  // Pengguna yang sudah login tidak perlu login kembali
  if (
    to.meta.guestOnly &&
    auth.isAuthenticated
  ) {
    return auth.dashboardPath
  }

  // Pemeriksaan role pengguna
  if (to.meta.roles) {
    if (
      !auth.role ||
      !to.meta.roles.includes(auth.role)
    ) {
      return {
        name: 'forbidden',
      }
    }
  }

  return true
})

router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} | NusaActivity`
    : 'NusaActivity'
})

export default router