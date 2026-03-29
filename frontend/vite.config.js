import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/auth': 'http://localhost:8000',
      '/livros': 'http://localhost:8000',
      '/clientes': 'http://localhost:8000',
      '/reservas': 'http://localhost:8000',
    },
  },
})
