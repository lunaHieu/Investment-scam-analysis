import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'ENG01_')
  return {
    plugins: [react()],
    cacheDir: env.ENG01_VITE_CACHE || '../reports/local/vite-cache',
    server: {
      host: '127.0.0.1', port: 5173, strictPort: true,
      proxy: {
        '/api': { target: env.ENG01_API_TARGET || 'http://127.0.0.1:8001', changeOrigin: false },
        '/internal/v1/admin': { target: env.ENG01_API_TARGET || 'http://127.0.0.1:8001', changeOrigin: false },
        '/internal/v1/pilot': { target: env.ENG01_API_TARGET || 'http://127.0.0.1:8001', changeOrigin: false },
        '/internal/v1/core': { target: env.ENG01_API_TARGET || 'http://127.0.0.1:8001', changeOrigin: false },
      },
    },
  }
})
