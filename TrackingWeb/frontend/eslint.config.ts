import eslint from '@eslint/js'
import pluginVue from 'eslint-plugin-vue'
import * as parserVue from 'vue-eslint-parser'
import configPrettier from 'eslint-config-prettier'
import * as parserTypeScript from '@typescript-eslint/parser'
import pluginTypeScript from '@vue/eslint-config-typescript'
import oxlint from 'eslint-plugin-oxlint'
import pluginVitest from '@vitest/eslint-plugin'

export default [
  {
    name: 'app/files-to-lint',
    files: ['**/*.{ts,mts,tsx,vue}'],
  },

  {
    name: 'app/files-to-ignore',
    ignores: ['**/dist/**', '**/dist-ssr/**', '**/coverage/**', '**/node_modules/**'],
  },

  eslint.configs.recommended,
  ...pluginVue.configs['flat/essential'],
  ...pluginTypeScript(),
  oxlint.configs['flat/recommended'],
  configPrettier,

  {
    plugins: {
      vitest: pluginVitest,
    },
    rules: {
      'vitest/consistent-test-it': ['error', { fn: 'it' }],
    },
  },

  {
    files: ['**/*.vue'],
    languageOptions: {
      parser: parserVue,
      parserOptions: {
        ecmaVersion: 'latest',
        extraFileExtensions: ['.vue'],
        parser: parserTypeScript,
        sourceType: 'module',
      },
    },
  },
]
