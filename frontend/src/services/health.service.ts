import api from '@/services/api'

import type {
  HealthResponse,
  DatabaseHealthResponse,
} from '@/types/health'

export const healthService = {
  async checkBackend(): Promise<HealthResponse> {
    const response = await api.get<HealthResponse>(
      '/health',
    )

    return response.data
  },

  async checkDatabase(): Promise<DatabaseHealthResponse> {
    const response = await api.get<DatabaseHealthResponse>(
      '/health/database',
    )

    return response.data
  },
}