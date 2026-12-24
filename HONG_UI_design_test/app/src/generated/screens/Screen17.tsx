import { ArrowLeft as ArrowLeftIcon, Check as CheckIcon, ChevronDown as ChevronDownIcon, CornerDownLeft as CornerDownLeftIcon, Hourglass as HourglassIcon, LoaderCircle as LoaderCircleIcon, Mic as MicIcon, Plus as PlusIcon, Square as SquareIcon } from 'lucide-react'
import TopBar3 from '../shared/TopBar3'

export default function Screen17() {
  return (
    <div data-name={"AI 內測（受測人設）"} style={{width: 1440, height: 888, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar3 />
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <div data-name={"Project Nav"} style={{width: 232, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset -1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "16px 14px"}}>
          <div data-name={"Nav Label"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 6px 4px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"目前專案"}</div>
          </div>
          <div data-name={"New Project"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
            <PlusIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 600, whiteSpace: "pre"}}>{"新增專案"}</div>
          </div>
          <div data-name={"Project Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "10px 0px 6px 0px"}}>
            <div data-name={"Back"} style={{width: 32, height: 44, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ArrowLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
            </div>
            <div data-name={"Project Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, whiteSpace: "pre"}}>{"藥問就問"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1→100・AI 內測進行中"}</div>
            </div>
          </div>
          <div data-name={"Nav 產品需求"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"產品需求"}</div>
          </div>
          <div data-name={"Nav 研究中心"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究中心"}</div>
          </div>
          <div data-name={"Nav 設計方案"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"設計方案"}</div>
          </div>
          <div data-name={"Nav 開發原型"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"開發原型"}</div>
          </div>
          <div data-name={"Nav 測試驗證"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"測試驗證"}</div>
          </div>
          <div data-name={"Nav 決策紀錄"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"決策紀錄"}</div>
          </div>
          <div data-name={"Nav 交付文件"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"交付文件"}</div>
          </div>
        </div>
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div data-name={"Title Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"AI 內測進行中"}</div>
              </div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"6 位人設照「查到一顆藥怎麼吃」各走一遍・原型 v1.0"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Run Status"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: 24}}>
            <div data-name={"Elapsed Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "center"}}>
              <div data-name={"Spinner"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <LoaderCircleIcon size={22} style={{width: 22, height: 22, position: "relative", flexShrink: 0, color: "var(--brand-primary)"}} />
              </div>
              <div data-name={"Elapsed Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"大約還要"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 28, fontWeight: 800, letterSpacing: -0.3, whiteSpace: "pre"}}>{"2 分鐘"}</div>
              </div>
              <div data-name={"Remaining Block"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-end"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"已執行"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, whiteSpace: "pre"}}>{"1 分 02 秒"}</div>
              </div>
              <div data-name={"停止內測 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 16px"}}>
                <SquareIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"停止內測"}</div>
              </div>
            </div>
            <div data-name={"Progress Block"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
              <div data-name={"Progress Labels"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"總共 6 位人設・正在測第 3 位"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"已完成 2／6"}</div>
              </div>
              <div data-name={"Progress Track"} style={{alignSelf: "stretch", height: 8, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-start"}}>
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--action-primary)", borderRadius: 999}} />
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--action-primary)", borderRadius: 999}} />
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--brand-primary)", borderRadius: 999}} />
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--bg-muted)", borderRadius: 999}} />
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--bg-muted)", borderRadius: 999}} />
                <div style={{flex: "1 1 0", minWidth: 0, height: 8, position: "relative", background: "var(--bg-muted)", borderRadius: 999}} />
              </div>
            </div>
            <div data-name={"Current Persona"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 16, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", gap: 14, alignItems: "center", padding: 16}}>
              <div style={{width: 56, height: 56, position: "relative", flexShrink: 0, background: "url('/images/persona-grandma-81.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div data-name={"Current Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                <div data-name={"Current Head"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"等孫奶奶"}</div>
                  <div data-name={"Running Tag"} style={{position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"測試中・0:23"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"正在走第 2 頁「劑量」・任務步驟 2／3"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"放聲思考：「這個 13 是一天吃 13 次嗎？字好小。」"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Persona Queue"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "12px 16px"}}>
            <div data-name={"Queue Row 獨居阿姨"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#00000000", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"1"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-aunt-68.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0:18・卡住 1 處"}</div>
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <CheckIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"完成"}</div>
              </div>
            </div>
            <div data-name={"Queue Row 自查伯伯"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#00000000", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"2"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-uncle-72.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"自查伯伯"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0:21・卡住 2 處"}</div>
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <CheckIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"完成"}</div>
              </div>
            </div>
            <div data-name={"Queue Row 等孫奶奶"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"3"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-grandma-81.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"等孫奶奶"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"第 2 頁 劑量"}</div>
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <LoaderCircleIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"測試中"}</div>
              </div>
            </div>
            <div data-name={"Queue Row 老花爺爺"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, opacity: 0.6, background: "#00000000", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"4"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-grandpa-76.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"老花爺爺"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"下一位"}</div>
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <HourglassIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"排隊中"}</div>
              </div>
            </div>
            <div data-name={"Queue Row 代拿女兒"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, opacity: 0.6, background: "#00000000", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"5"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-daughter-34.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"代拿女兒"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <HourglassIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"排隊中"}</div>
              </div>
            </div>
            <div data-name={"Queue Row 謹慎藥師"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, opacity: 0.6, background: "#00000000", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: 8}}>
              <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"6"}</div>
              <div style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "url('/images/persona-pharmacist-45.png') center / cover no-repeat", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"謹慎藥師"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Queue Status"} style={{width: 76, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center"}}>
                <HourglassIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"排隊中"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"開始跑了。6 位人設會照同一個任務各走一遍。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"跑完我會整理成熱點圖和問題清單，低信心的地方會另外標出來。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"我可以先離開這頁嗎？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"可以。離開也會繼續跑，跑完會通知你，結果留在這一頁。"}</div>
          </div>
          <div data-name={"Composer"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF00", boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
            <div data-name={"Input Box"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "0px 2px 8px 0px #18171C0D, inset 0 0 0 1px #D9D9D9", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 16px"}}>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"說說要改什麼…"}</div>
              <CornerDownLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
            </div>
            <div data-name={"Composer Tools"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 6px"}}>
              <PlusIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              <div data-name={"Voice Input"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 2, alignItems: "center"}}>
                <MicIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <ChevronDownIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Agent Status"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"研究大師"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"正在內測・1 分 02 秒"}</div>
                <LoaderCircleIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
