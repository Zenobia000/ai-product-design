import { readFileSync, realpathSync } from 'node:fs'
import { isAbsolute, sep } from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The page may only be built from its own source and the installed packages. pocrt/sandbox.py checks which files exist; this checks what is really used.
const src = realpathSync('src') + sep
const roots = [src, realpathSync('node_modules') + sep]
const packages = new Set(Object.keys(JSON.parse(readFileSync('package.json', 'utf-8')).dependencies))
const ownFilesOnly = {
  name: 'own-files-only',
  enforce: 'pre',
  load(id) {
    const file = id.split('?')[0]
    if (id.startsWith('\0') || !isAbsolute(file)) return null
    let real
    try { real = realpathSync(file) } catch { return null }
    if (real !== realpathSync('index.html') && !roots.some((r) => real.startsWith(r))) this.error('BUILD GATE: file outside this version: ' + id)
    return null
  },
}

// Runs after JSX has become plain js and before vite handles import.meta.glob, new URL(..., import.meta.url) and workers
const plainImportsOnly = {
  name: 'plain-imports-only',
  apply: 'build',                // the dev server adds import.meta.hot to every module itself
  transform(code, id) {
    if (!id.startsWith(src) || !/\.jsx?$/.test(id)) return null
    const check = (n, parent) => {
      if (n.type === 'MetaProperty' && n.meta.name === 'import' && !(parent.type === 'MemberExpression' && !parent.computed && parent.property.name === 'env')) this.error('BUILD GATE: import.meta')
      if (/^(Import|ExportNamed|ExportAll)(Declaration|Expression)$/.test(n.type) && n.source) {
        const ref = n.source.value
        const name = typeof ref === 'string' && ref.split('/').slice(0, ref.startsWith('@') ? 2 : 1).join('/')
        if (!name && !(typeof ref === 'string' && ref.startsWith('/')) || /[?\\%]/.test(ref) || !/^[./]/.test(ref) && !packages.has(name)) this.error('BUILD GATE: import of ' + String(ref).slice(0, 80))
      }
      for (const v of Object.values(n)) for (const c of Array.isArray(v) ? v : [v]) if (c && typeof c.type === 'string') check(c, n)
    }
    check(this.parse(code), {})
    return null
  },
}

// base './' so the build works under any /preview/<project>/<version>/ path. css.modules off: `composes` and `@value` read other files
export default defineConfig({ base: './', plugins: [ownFilesOnly, react(), plainImportsOnly], css: { modules: false }, build: { outDir: 'dist', emptyOutDir: true } })
