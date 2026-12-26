import React, { useEffect, useReducer, useRef, useState } from 'react'
import { useStore } from './store.jsx'
import { usePage } from './ui.jsx'
import { clock, durationText, elapsedValue, fmtFigure, sortRows, summarize } from './worktools.js'

/* ---------- timer ----------
 * One entry per timer id, kept OUTSIDE React: another page of the prototype leaves it running, a reload starts from nothing (like all other data here).
 * It is changed synchronously, so the second click of a double click already sees the new state. */
const timers = new Map()
const watchers = new Set()
const timerOf = (id) => timers.get(id) || { start: null, picked: {}, said: '' }
const setTimer = (id, patch) => { timers.set(id, { ...timerOf(id), ...patch }); watchers.forEach((f) => f()) }

const fill = (tpl, row) => String(tpl)
  .replace(/\{now\}/g, new Date().toTimeString().slice(0, 5))
  .replace(/\{(\w+)\}/g, (m, k) => (row[k] != null ? String(row[k]) : m))
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}` }

/** Start → running time → stop adds one record: what was picked + the time it took, in `field`. */
export function Timer({ id, title = '計時', collection, field, unit = 'minutes', fields = [], dateField, values = {}, startLabel = '開始', stopLabel = '結束', successText = '已記下 {elapsed}' }) {
  const { list, add } = useStore()
  const [, redraw] = useReducer((n) => n + 1, 0)
  const [err, setErr] = useState({})
  const { start, picked, said } = timerOf(id)
  const running = start !== null
  useEffect(() => { watchers.add(redraw); return () => { watchers.delete(redraw) } }, [])
  useEffect(() => {
    if (!running) return undefined
    const t = setInterval(redraw, 500)                          // only draws: the time itself is always now minus start, so a tab in the background loses nothing
    document.addEventListener('visibilitychange', redraw)
    return () => { clearInterval(t); document.removeEventListener('visibilitychange', redraw) }
  }, [running])
  const optionsOf = (f) => {
    const src = f.options_from
    const live = src ? list(src.collection).map((r) => String(r[src.field] ?? '').trim()) : []
    return [...new Set([...(f.options || []).map(String), ...live])].filter(Boolean)
  }
  const pick = (name, v) => { if (timerOf(id).start === null) setTimer(id, { picked: { ...timerOf(id).picked, [name]: v } }) }
  const begin = () => {
    if (timerOf(id).start !== null) return
    const bad = Object.fromEntries(fields.filter((f) => f.required && !String(timerOf(id).picked[f.name] ?? '').trim()).map((f) => [f.name, `請先填${f.label}`]))
    setErr(bad)
    if (!Object.keys(bad).length) {
      const what = fields.map((f) => String(timerOf(id).picked[f.name] ?? '').trim()).find(Boolean)
      setTimer(id, { start: Date.now(), said: what ? `計時中：${what}` : '計時中' })
    }
  }
  const end = () => {
    const now = timerOf(id)
    if (now.start === null) return
    const ms = Math.max(0, Date.now() - now.start)
    const row = {}
    fields.forEach((f) => { const v = now.picked[f.name]; if (v !== undefined && v !== '') row[f.name] = f.type === 'number' ? Number(v) : String(v).trim() })
    row[field] = elapsedValue(ms, unit)
    if (dateField) row[dateField] = today()
    const known = { ...row, elapsed: durationText(row[field], unit), today: today() }
    const fixed = Object.fromEntries(Object.entries(values || {}).map(([k, v]) => [k, typeof v === 'string' ? fill(v, known) : v]))
    setTimer(id, { start: null, picked: {}, said: fill(successText, known) })
    add(collection, { ...fixed, ...row })
  }
  const ms = running ? Math.max(0, Date.now() - start) : 0
  const btn = 'px-4 py-2 min-h-[44px] rounded-card font-medium border focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary'
  // both buttons stay where they are and the unusable one is only marked so: a double click never lands on the other one, and the keyboard focus is not lost
  const look = (on) => (on ? 'bg-primary text-primary-fg border-primary' : 'bg-bg text-muted border-line cursor-not-allowed')
  return (
    <section data-testid="timer" data-state={running ? 'running' : 'idle'} aria-label={title} className="poc-card rounded-card border border-line bg-surface p-4 space-y-4">
      <h2 className="font-semibold">{title}</h2>
      {fields.map((f) => (
        <label key={f.name} className="block">
          <span className="text-sm font-medium">{f.label}{f.required && <span className="text-danger"> *</span>}</span>
          {f.type === 'select' ? (
            <select name={f.name} value={picked[f.name] ?? ''} disabled={running} onChange={(e) => pick(f.name, e.target.value)}
              className="mt-1 w-full border border-line rounded-card px-3 py-2 bg-surface disabled:bg-bg disabled:text-muted">
              <option value="">請選擇</option>
              {optionsOf(f).map((o) => <option key={o}>{o}</option>)}
            </select>
          ) : (
            <input name={f.name} type={f.type === 'number' ? 'number' : 'text'} value={picked[f.name] ?? ''} disabled={running} placeholder={f.placeholder || ''} onChange={(e) => pick(f.name, e.target.value)}
              className="mt-1 w-full border border-line rounded-card px-3 py-2 disabled:bg-bg disabled:text-muted" />
          )}
          {err[f.name] && !running && !String(picked[f.name] ?? '').trim() && <span className="text-danger text-sm" role="alert">{err[f.name]}</span>}
        </label>
      ))}
      <div role="timer" aria-live="off" aria-label="經過時間" data-testid="timer-elapsed" className="text-3xl font-bold tabular-nums">{clock(ms)}</div>
      <div className="flex flex-wrap gap-2">
        <button type="button" data-testid="timer-start" aria-disabled={running} onClick={begin} className={`${btn} ${look(!running)}`}>{startLabel}</button>
        <button type="button" data-testid="timer-stop" aria-disabled={!running} onClick={end} className={`${btn} ${look(running)}`}>{stopLabel}</button>
      </div>
      <p role="status" data-testid="timer-status" className="text-sm">{said}</p>
      <p data-testid="timer-note" className="text-xs text-muted">換到別頁會繼續計時；重新整理頁面會歸零，還沒按「{stopLabel}」的這次不會留下紀錄。</p>
    </section>
  )
}

/* ---------- group_summary ---------- */
/** One line per group over one or two collections: totals and a ratio of two totals. All of it is computed from the records of the moment. */
export function GroupSummary({ title, groupBy, groupLabel = '項目', columns = [], sort, order = 'desc', emptyText = '還沒有可以比較的紀錄', noRatioText = '尚無資料' }) {
  const { list } = useStore()
  const { forced } = usePage()
  const [by, setBy] = useState({ key: sort || columns[columns.length - 1]?.key, desc: order !== 'asc' })
  const rows = forced === 'empty' ? [] : sortRows(summarize(columns, groupBy, list), by.key, by.desc)
  const box = useRef(null)
  const [wide, setWide] = useState(false)
  useEffect(() => {
    const el = box.current
    if (!el) return undefined
    const see = () => setWide(el.scrollWidth > el.clientWidth + 1)
    see()
    const o = new ResizeObserver(see)
    o.observe(el); o.observe(el.firstChild)
    return () => o.disconnect()
  }, [rows.length === 0])
  const sorted = columns.find((c) => c.key === by.key)
  // a ratio without a denominator says what is missing in the design's own words; everything else that cannot be computed is simply not there
  const blank = (c, cells) => (c.ratio && cells[c.ratio.num] !== null ? noRatioText : '尚無資料')
  const toggle = (key) => setBy((p) => (p.key === key ? { key, desc: !p.desc } : { key, desc: key !== '' }))
  const head = (key, label, right) => {
    const on = by.key === key
    return (
      <th key={key} scope="col" aria-sort={on ? (by.desc ? 'descending' : 'ascending') : 'none'} className={`p-2 align-bottom ${right ? 'text-right' : 'text-left'}`}>
        <button type="button" data-testid={`summary-sort-${key || 'group'}`} onClick={() => toggle(key)} className={`min-h-[44px] font-medium underline-offset-4 hover:underline ${right ? 'text-right' : 'text-left'}`}>
          {label}<span aria-hidden="true">{on ? (by.desc ? ' ↓' : ' ↑') : ''}</span>
        </button>
      </th>
    )
  }
  return (
    <section data-testid="group-summary" aria-label={title || '比較'} className="poc-card rounded-card border border-line bg-surface p-4 min-w-0">
      {title && <h2 className="font-semibold mb-2">{title}</h2>}
      {rows.length === 0 ? <p data-testid="summary-empty" className="text-muted text-sm">{emptyText}</p> : (<>
        <p data-testid="summary-order" className="text-sm text-muted mb-1">{sorted ? `依「${sorted.label}」由${by.desc ? '高到低' : '低到高'}排列` : `依「${groupLabel}」排列`}，按欄名可以換排序{wide ? '，左右滑動看其他欄' : ''}</p>
        <div ref={box} role="region" aria-label={`${title || '比較'}，可以左右捲動`} tabIndex={0} className="overflow-x-auto max-w-full">
          <table className="w-full text-sm">
            <thead><tr className="border-b border-line">{head('', groupLabel, false)}{columns.map((c) => head(c.key, c.label, true))}</tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.name} data-testid="summary-row" data-group={r.name} className="border-b border-line last:border-0">
                  <th scope="row" className="p-2 text-left font-medium min-w-[5rem] max-w-[10rem]">{r.name}</th>
                  {columns.map((c) => (
                    <td key={c.key} data-testid="summary-cell" data-key={c.key} data-value={r.cells[c.key] ?? ''} className="p-2 text-right tabular-nums whitespace-nowrap">
                      {r.cells[c.key] === null ? <span className="text-muted">{blank(c, r.cells)}</span> : `${c.prefix || ''}${fmtFigure(r.cells[c.key])}${c.suffix || ''}`}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </>)}
      <p data-testid="summary-note" className="mt-2 text-xs text-muted">由這份原型裡的紀錄即時算出，包含示範資料，不是真實數據</p>
    </section>
  )
}
