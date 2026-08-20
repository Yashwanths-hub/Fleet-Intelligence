import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// Use 127.0.0.1 explicitly — avoids Windows localhost→::1 (IPv6) DNS mismatch.
// Vite (Node.js) will proxy HTTP calls to this address server-side.
const backendTarget = process.env.BACKEND_URL || process.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000'
const wsTarget = backendTarget.replace(/^http/, 'ws')

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
    dedupe: ['react', 'react-dom'],
  },
  server: {
    // true = bind to all interfaces (0.0.0.0 + ::) so both
    // http://localhost:5173 and http://127.0.0.1:5173 work in the browser.
    host: true,
    port: 5173,
    proxy: {
      '/api': {
        target: backendTarget,
        changeOrigin: true,
        secure: false,
        // Log proxy errors to terminal for easier debugging
        configure: (proxy) => {
          proxy.on('error', (err) => {
            console.error('[vite-proxy] /api error:', err.message)
          })
        },
      },
      '/ws': {
        target: wsTarget,
        ws: true,
        changeOrigin: true,
      },
    },
  },
})
