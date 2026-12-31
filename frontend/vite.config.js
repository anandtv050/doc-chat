import react from '@vitejs/plugin-react'
import { cpSync } from 'node:fs'
import process from 'node:process'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'

const API = process.env.API_URL || 'http://localhost:8000'
const here = (path) => fileURLToPath(new URL(path, import.meta.url))

// PDF.js loads character maps, fonts and image decoders at run time. Serve our own copies
// (git-ignored); under /assets because that is what FastAPI already serves in production.
for (const folder of ['cmaps', 'standard_fonts', 'wasm']) {
  cpSync(here(`node_modules/pdfjs-dist/${folder}`), here(`public/assets/pdfjs/${folder}`), { recursive: true })
}

export default defineConfig({
  plugins: [react()],
  resolve: {
    // The "legacy" PDF.js build also runs on browsers a year or two old (iOS 18).
    alias: [{ find: /^pdfjs-dist$/, replacement: 'pdfjs-dist/legacy/build/pdf.mjs' }],
  },
  // PDF.js is ~700 kB. It is a separate file, fetched only when a document is opened.
  build: { chunkSizeWarningLimit: 750 },
  server: {
    port: 5173,
    strictPort: true, // the backend redirects here after login, so the port must not drift
    proxy: {
      '/api': API,
      '/auth': API,
      '/documents': API,
      '/ask': API,
      '/me': API,
      '/messages': API,
      '/plans': API,
    },
  },
})
