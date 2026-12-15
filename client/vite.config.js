import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // dostupno i sa drugih racunara u mrezi
    port: 5173,
  },
})