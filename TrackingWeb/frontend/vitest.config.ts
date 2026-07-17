import { fileURLToPath } from 'node:url'
import { configDefaults, defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  test: {
    globals: true,
    environment: 'jsdom',
    include: ['src/**/__tests__/*'],
    exclude: [...configDefaults.exclude, 'e2e'],
    root: fileURLToPath(new URL('./', import.meta.url))
  }
})
