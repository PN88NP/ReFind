
import axios from 'axios'
import { supabase } from './supabase'

export const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
        'http://127.0.0.1:8000/api/v1',

    headers: {
          'ngrok-skip-browser-warning': 'true',
        },

    timeout: 300_000,


})

api.interceptors.request.use(async (config) => {
  const { data } = await supabase.auth.getSession()

  if (data.session?.access_token) {
    config.headers.Authorization =
      `Bearer ${data.session.access_token}`
  }

  return config
})

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg)
        .join(', ')
    }

    if (!error.response) {
      return 'Cannot connect to the server. Please try again.'
    }

    return error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Something went wrong. Please try again.'
}

export default api
