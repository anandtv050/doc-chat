import react from '@vitejs/plugin-react'
import process from 'node:process'
import { defineConfig } from 'vite'

const API = process.env.API_URL || 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true, // the backend redirects here after login, so the port must not drift
    proxy: {
      '/auth': API,
      '/documents': API,
      '/ask': API,
      '/me': API,
    },
  },
})
