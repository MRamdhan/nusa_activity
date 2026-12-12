const TOKEN_KEY = 'nusa_activity_access_token'

export const authStorage = {
  getToken(): string | null {
    return sessionStorage.getItem(TOKEN_KEY)
  },

  setToken(token: string): void {
    sessionStorage.setItem(TOKEN_KEY, token)
  },

  removeToken(): void {
    sessionStorage.removeItem(TOKEN_KEY)
  },
}