import { defineConfig, transformWithOxc } from 'vite'
import react from '@vitejs/plugin-react'

// Vite only parses JSX in .jsx files; this project keeps JSX in .js files.
const jsxInJs = {
  name: 'jsx-in-js',
  enforce: 'pre',
  async transform(code, id) {
    if (id.endsWith('.js') && !id.includes('node_modules')) {
      return transformWithOxc(code, id, {
        lang: 'jsx',
        sourceType: 'module',
        jsx: { runtime: 'automatic' },
      })
    }
  },
}

export default defineConfig(({ mode }) => ({
  plugins: [jsxInJs, react()],
  build: {
    outDir: '../static/frontend',
    emptyOutDir: false,
    minify: mode === 'production',
    rolldownOptions: {
      input: 'index.js',
      output: {
        entryFileNames: 'main.js',
        format: 'iife',
      },
    },
  },
}))
