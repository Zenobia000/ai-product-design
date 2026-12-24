import { useEffect, useLayoutEffect, useRef, useState, type MouseEvent } from 'react'
import { resolve } from './resolve'
import { screens } from './generated'

const readHash = () => Math.max(0, screens.findIndex((s) => s.id === location.hash.slice(1)))
const groups = [...new Set(screens.map((s) => s.group))]
// 做過手機版面的畫面（樣式在 mobile.css）
const mobileReady = ['APp94', 'S9bD7', 'rpj4O']

export default function App() {
  const [index, setIndex] = useState(readHash)
  const [hints, setHints] = useState(true)
  const [scale, setScale] = useState(1)
  const [menu, setMenu] = useState(() => window.innerWidth >= 900)
  const [height, setHeight] = useState(0)
  const [narrow, setNarrow] = useState(() => window.innerWidth < 600)
  const [preview, setPreview] = useState(false)
  const [toast, setToast] = useState('')
  const viewport = useRef<HTMLDivElement>(null)
  const stage = useRef<HTMLDivElement>(null)
  const screen = screens[index]
  const canMobile = mobileReady.includes(screen.id)
  const mobile = canMobile && (narrow || preview)

  useEffect(() => {
    const onResize = () => setNarrow(window.innerWidth < 600)
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])
  const go = (id: string) => {
    if (window.innerWidth < 900) setMenu(false)
    location.hash = id
  }

  useEffect(() => {
    const onHash = () => setIndex(readHash())
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  // 依視窗大小等比縮放：同時看寬和高，長頁面只要求第一屏完整
  useLayoutEffect(() => {
    const fit = () => {
      if (!viewport.current || !stage.current) return
      if (mobile) {
        setScale(1)
        setHeight(stage.current.offsetHeight)
        return
      }
      const { clientWidth, clientHeight } = viewport.current
      const pad = parseFloat(getComputedStyle(viewport.current).paddingLeft) * 2
      const firstFold = Math.min(stage.current.offsetHeight, (screen.width * 900) / 1440)
      const next = Math.min((clientWidth - pad) / screen.width, (clientHeight - pad) / firstFold)
      setScale(next)
      setHeight(stage.current.offsetHeight * next)
    }
    fit()
    viewport.current?.scrollTo(0, 0)
    const observer = new ResizeObserver(fit)
    observer.observe(viewport.current!)
    observer.observe(stage.current!)
    return () => observer.disconnect()
  }, [screen, mobile])

  // 標出可點的地方
  useEffect(() => {
    stage.current?.querySelectorAll('div').forEach((el) => {
      const result = resolve(el, screen.id)
      // 外層和內層文字相同時只框外層
      const parent = el.parentElement
      const outermost = !parent || parent.textContent?.trim() !== el.textContent?.trim() || !resolve(parent, screen.id)
      el.classList.toggle('hotspot', outermost && result !== null && 'to' in result)
      el.classList.toggle('nowhere', outermost && result !== null && 'missing' in result)
    })
  }, [screen])

  const onClick = (event: MouseEvent) => {
    let missing = ''
    for (let el = event.target as Element | null; el && el !== stage.current; el = el.parentElement) {
      const result = resolve(el, screen.id)
      if (!result) continue
      if ('missing' in result) {
        missing ||= result.missing
        if (!el.textContent?.trim()) break // 純圖示按鈕：不要被外層整列的跳轉帶走
      }
      else if (result.to === 'back') return history.length > 1 ? history.back() : go(screens[Math.max(0, index - 1)].id)
      else return go(result.to)
    }
    if (missing) setToast(`設計稿沒有「${missing}」的對應畫面`)
  }

  useEffect(() => {
    if (!toast) return
    const timer = setTimeout(() => setToast(''), 2200)
    return () => clearTimeout(timer)
  }, [toast])

  useEffect(() => setToast(''), [screen])

  return (
    <div className={['shell', hints && 'hints', !menu && 'no-menu'].filter(Boolean).join(' ')}>
      <aside>
        <h1>ProdVigator</h1>
        {groups.map((group) => (
          <section key={group}>
            <h2>{group}</h2>
            {screens.map((s) =>
              s.group === group ? (
                <button key={s.id} className={s.id === screen.id ? 'on' : ''} onClick={() => go(s.id)}>
                  {s.title.replace(group, '').trim()}
                  {mobileReady.includes(s.id) && ' 📱'}
                </button>
              ) : null,
            )}
          </section>
        ))}
      </aside>
      <main>
        <header>
          <button onClick={() => setMenu(!menu)}>{menu ? '收合清單' : '畫面清單'}</button>
          <button disabled={index === 0} onClick={() => go(screens[index - 1].id)}>上一頁</button>
          <button disabled={index === screens.length - 1} onClick={() => go(screens[index + 1].id)}>下一頁</button>
          <div>
            <strong>{screen.title}</strong>
            <p>{screen.note}</p>
          </div>
          {canMobile && !narrow && <button onClick={() => setPreview(!preview)}>{preview ? '回電腦版' : '手機版預覽'}</button>}
          <label>
            <input type="checkbox" checked={hints} onChange={(e) => setHints(e.target.checked)} />
            標出可點處
          </label>
        </header>
        <div className="viewport" ref={viewport}>
          <div style={{ width: mobile ? 'min(390px, 100%)' : screen.width * scale, height, margin: '0 auto' }}>
            <div ref={stage} className={mobile ? 'stage m' : 'stage'} onClick={onClick} style={mobile ? undefined : { width: screen.width, transform: `scale(${scale})` }}>
              <screen.Component />
            </div>
          </div>
        </div>
      </main>
      {toast && <div className="toast" role="status">{toast}</div>}
    </div>
  )
}
