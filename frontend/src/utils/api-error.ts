import axios from 'axios'

export function getApiError(
  error: unknown,
): string {
  if (axios.isAxiosError(error)) {
    if (!error.response) {
      return 'Tidak dapat terhubung ke server.'
    }

    const status = error.response.status
    const detail = error.response.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg)
        .filter(Boolean)
        .join(', ')
    }

    if (status === 401) {
      return 'Email atau password tidak valid.'
    }

    if (status === 403) {
      return 'Anda tidak memiliki hak akses.'
    }

    if (status === 409) {
      return 'Email sudah terdaftar.'
    }

    if (status === 422) {
      return 'Data yang dimasukkan tidak valid.'
    }

    if (status >= 500) {
      return 'Terjadi kesalahan pada server.'
    }
  }

  return 'Terjadi kesalahan. Silakan coba kembali.'
}