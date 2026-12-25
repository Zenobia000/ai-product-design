import { realpathSync } from 'node:fs'
import { isAbsolute, sep } from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The page may only be built from its own source and the installed packages (pocrt/sandbox.py checks the text; this checks what is really opened)
const roots = ['src', 'node_modules'].map((d) => realpathSync(d) + sep)
const ownFilesOnly = {
  name: 'own-files-only',
  enforce: 'pre',
  load(id) {
    const file = id.split('?')[0]
    if (id.startsWith('\0') || !isAbsolute(file)) return null
    let real
    try { real = realpathSync(file) } catch { return null }
    if (real !== realpathSync('index.html') && !roots.some((r) => real.startsWith(r))) this.error('file outside this version: ' + id)
    return null
  },
}

// base './' so the build works under any /preview/<project>/<version>/ path
export default defineConfig({ base: './', plugins: [ownFilesOnly, react()], build: { outDir: 'dist', emptyOutDir: true } })
