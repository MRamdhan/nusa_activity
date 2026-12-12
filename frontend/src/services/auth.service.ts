import api from '@/services/api'

import type {
  User,
  LoginRequest,
  RegisterRequest,
  TokenResponse,
} from '@/types/auth'

export const authService = {
  async login(
    data: LoginRequest,
  ): Promise<TokenResponse> {
    const formData = new URLSearchParams()

    formData.append('username', data.email)
    formData.append('password', data.password)
    formData.append('grant_type', 'password')

    const response = await api.post<TokenResponse>(
      '/auth/login',
      formData,
      {
        headers: {
          'Content-Type':
            'application/x-www-form-urlencoded',
        },
      },
    )

    return response.data
  },

  async register(
    data: RegisterRequest,
  ): Promise<User> {
    const response = await api.post<User>(
      '/auth/register',
      data,
    )

    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>(
      '/users/me',
    )

    return response.data
  },
}