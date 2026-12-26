/* The arithmetic of timer and group_summary, without React. */

// ms per unit, and how far a value is rounded: a few seconds must still be more than 0 in every unit
const UNITS = { seconds: [1000, 0], minutes: [60000, 2], hours: [3600000, 4] }

/** The time that passed, in the unit the field uses. Not padded: only a value that would round to 0 becomes the smallest step. */
export function elapsedValue(ms, unit) {
  const [size, digits] = UNITS[unit] || UNITS.minutes
  return Math.max(10 ** -digits, Number((ms / size).toFixed(digits)))
}

/** A stored value back as words (「1 秒」, 「1 小時 5 分」): 0.03 in a field of minutes says nothing to a reader. null = not a number. */
export function durationText(v, unit) {
  const n = numberOf(v)
  return n === null || n < 0 ? null : spoken(Math.round((n * (UNITS[unit] || UNITS.minutes)[0]) / 1000) * 1000)
}

const parts = (ms) => { const s = Math.floor(ms / 1000); return [Math.floor(s / 3600), Math.floor(s / 60) % 60, s % 60] }
export const clock = (ms) => parts(ms).map((n) => String(n).padStart(2, '0')).join(':')
export function spoken(ms) {
  const [h, m, s] = parts(ms)
  return [h && `${h} 小時`, m && `${m} 分`, (s || !(h || m)) && `${Math.max(s, h || m ? 0 : 1)} 秒`].filter(Boolean).join(' ')
}

/** A number, or null for anything else (words, blanks, lists): such a value is left out, it never turns a total into NaN. */
export function numberOf(x) {
  if (typeof x === 'number') return Number.isFinite(x) ? x : null
  const t = typeof x === 'string' ? x.replace(/,/g, '').trim() : ''
  return /^-?\d+(\.\d+)?$/.test(t) ? Number(t) : null
}

const matches = (r, where) => Object.entries(where || {}).every(([k, x]) => String(r[k] ?? '').trim() === String(x).trim())
const groupOf = (r, field) => { const v = r[field]; return v == null || typeof v === 'object' ? '' : String(v).trim() }

/** → [{name, cells:{key: number|null}}]. A group found in any of the collections is a line.
 *  null = there is nothing to compute it from: no record of this group, or none with a number. That is not 0, which would read as the worst.
 *  0 = there are records and they add up to 0, or none of them meets `where`. */
export function summarize(columns, groupBy, rowsOf) {
  const plain = columns.filter((c) => !c.ratio)
  const groups = new Map()
  const inGroup = (c) => (r) => groupOf(r, c.group_by || groupBy)
  plain.forEach((c) => rowsOf(c.collection).forEach((r) => { const n = inGroup(c)(r); if (n && !groups.has(n)) groups.set(n, {}) }))
  groups.forEach((cells, name) => {
    plain.forEach((c) => {
      const mine = rowsOf(c.collection).filter((r) => inGroup(c)(r) === name)
      const rows = mine.filter((r) => matches(r, c.where))
      const xs = rows.map((r) => numberOf(r[c.field])).filter((x) => x !== null)
      const sum = xs.reduce((a, b) => a + b, 0)
      cells[c.key] = c.agg === 'count' ? rows.length : xs.length ? (c.agg === 'avg' ? sum / xs.length : sum) : c.agg !== 'avg' && mine.length && !rows.length ? 0 : null
    })
    columns.filter((c) => c.ratio).forEach((c) => {
      const num = cells[c.ratio.num], den = cells[c.ratio.den]
      const v = num == null || !den ? null : (num / den) * (Number(c.ratio.scale) || 1)
      cells[c.key] = Number.isFinite(v) ? v : null
    })
  })
  return [...groups].map(([name, cells]) => ({ name, cells }))
}

/** key '' = the group's name. What cannot be computed is always last, whichever way it is sorted. */
export function sortRows(rows, key, desc) {
  const byName = (a, b) => a.name.localeCompare(b.name, 'zh-Hant')
  return [...rows].sort((a, b) => {
    if (!key) return desc ? byName(b, a) : byName(a, b)
    const x = a.cells[key] ?? null, y = b.cells[key] ?? null
    if (x === null || y === null) return x === y ? byName(a, b) : x === null ? 1 : -1
    return (desc ? y - x : x - y) || byName(a, b)
  })
}

export function fmtFigure(n) {
  const a = Math.abs(n)
  return Number(n).toLocaleString('en-US', a > 0 && a < 1 ? { maximumSignificantDigits: 2 } : { maximumFractionDigits: a >= 100 ? 1 : 2 })
}
