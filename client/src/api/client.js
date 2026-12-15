import axios from 'axios'

// Svaka celina pravi svoj fajl u src/api/ (auth.js, locations.js, catches.js...)
// i uvozi ovu instancu:  import api from './client'
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})

// Interceptor za JWT token (A3) se dodaje ovde.

export default api