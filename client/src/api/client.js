import axios from 'axios'

export const TOKEN_KEY = 'token'

// Svaka celina pravi svoj fajl u src/api/ i uvozi ovu instancu:  import api from './client'
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})

// Token se automatski dodaje na svaki zahtev
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Ako server kaze 401 (token istekao ili odjavljen), korisnik se odjavljuje i na klijentu
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url || ''
    if (error.response?.status === 401 && !url.startsWith('/auth/login')) {
      localStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new Event('auth:logout'))
    }
    return Promise.reject(error)
  },
)

export default api