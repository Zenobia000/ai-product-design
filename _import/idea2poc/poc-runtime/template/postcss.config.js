import { realpathSync } from 'node:fs'
import { dirname, join, resolve, sep } from 'node:path'
import autoprefixer from 'autoprefixer'
import tailwindcss from 'tailwindcss'

// The css of a POC may only read its own src/. This looks at the parsed css, not at the text, so there is no second way to write a reference.
// It runs twice: before Tailwind (@config and @plugin run a file on this machine) and after it (class names such as bg-[url(...)] have become css).
const root = realpathSync('.')
const src = join(root, 'src') + sep
const outside = (file, ref) => {
  if (/^(data:|https?:\/\/|#)/i.test(ref)) return false                         // never read by the build; the page's CSP decides what loads
  return !file || /[\\?%]/.test(ref) || !(ref.startsWith('/') ? join(root, ref) : resolve(dirname(file), ref)).startsWith(src)
}
const gate = (css) => {
  css.walk((n) => {
    const file = n.source?.input?.file
    const stop = (what) => { throw n.error('BUILD GATE: ' + what) }
    if (!file || !file.startsWith(src) || !file.endsWith('.css')) stop('css from outside this version')
    if (n.type === 'atrule') {
      if (/^(config|plugin)$/i.test(n.name)) stop('@' + n.name + ' is not allowed')
      if (/^import$/i.test(n.name) && !/^\s*(url\(\s*)?['"]?https?:\/\//i.test(n.params)) stop('@import ' + n.params)
    }
    if (n.type !== 'decl') return
    const refs = [...n.value.matchAll(/url\(\s*(['"]?)(.*?)\1\s*\)/gis)].map((m) => m[2])
    if (/image-set\(/i.test(n.value)) refs.push(...[...n.value.replace(/type\(\s*(['"])image\/[\w+-]+\1\s*\)/gi, '').matchAll(/(['"])(.*?)\1/gs)].map((m) => m[2]))
    for (const r of refs) if (r && outside(file, r)) stop(r.slice(0, 80))
  })
}

export default { plugins: [gate, tailwindcss, autoprefixer, (css) => gate(css)] }
