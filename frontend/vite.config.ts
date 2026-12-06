import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import tailwindcss from '@tailwindcss/vite'

const devtoolsPlugins = process.env.VITE_DEVTOOLS === 'false' ? [] : [vueDevTools()]

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue(), tailwindcss(), ...devtoolsPlugins],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
})
