import { ArrowLeft as ArrowLeftIcon, Mic as MicIcon, Plus as PlusIcon } from 'lucide-react'
import Column1 from '../shared/Column1'
import TopBar2 from '../shared/TopBar2'

export default function Screen35() {
  return (
    <div data-name={"04 設計方案比較與決策"} style={{width: 1440, height: 900, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar2 />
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・等你選方案"}</div>
            </div>
          </div>
          <div data-name={"Nav 專案總覽"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"專案總覽"}</div>
          </div>
          <div data-name={"Nav 產品需求"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"產品需求"}</div>
          </div>
          <div data-name={"Nav 研究中心"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究中心"}</div>
          </div>
          <div data-name={"Nav 設計方案"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"設計方案"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
          </div>
          <div data-name={"Nav 開發原型"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"開發原型"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"設計方案比較"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究已確認・2 個方案・各 3 個關鍵頁面"}</div>
              </div>
            </div>
            <div data-name={"比較細節 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"比較細節"}</div>
            </div>
          </div>
          <div data-name={"Plan Cards"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
            <div data-name={"Plan A"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 2px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 16}}>
              <div data-name={"Preview"} style={{alignSelf: "stretch", height: 200, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 16, display: "flex", flexDirection: "row", gap: 18, alignItems: "center", justifyContent: "center"}}>
                <div data-name={"Key Page 1"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{alignSelf: "stretch", height: 24, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 5}} />
                  <div style={{alignSelf: "stretch", height: 24, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 5}} />
                  <div style={{alignSelf: "stretch", height: 24, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 5}} />
                </div>
                <div data-name={"Key Page 2"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, background: "#F6DDC4", borderRadius: 5}} />
                  <div style={{alignSelf: "stretch", height: 8, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 3}} />
                  <div style={{width: 44, height: 8, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "#E28F40", borderRadius: 5}} />
                </div>
                <div data-name={"Key Page 3"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{width: 30, height: 30, position: "relative", flexShrink: 0, background: "#E28F40", borderRadius: "50%"}} />
                  <div style={{alignSelf: "stretch", height: 8, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 3}} />
                  <div style={{width: 44, height: 8, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: 5}} />
                </div>
              </div>
              <div data-name={"Plan Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"A"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"流程精簡"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"已選 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"已選"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"3 步問完藥，快。長輩可能漏看劑量提醒。"}</div>
              <div data-name={"Metrics"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div data-name={"Metric Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "5px 10px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"難度　低"}</div>
                </div>
                <div data-name={"Metric Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "5px 10px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"3 步完成"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Plan B"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 16}}>
              <div data-name={"Preview"} style={{alignSelf: "stretch", height: 200, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "row", gap: 18, alignItems: "center", justifyContent: "center"}}>
                <div data-name={"Key Page 1"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{width: 44, height: 8, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 3}} />
                  <div style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 5}} />
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: 5}} />
                </div>
                <div data-name={"Key Page 2"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{width: 44, height: 8, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 3}} />
                  <div style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#F6DDC4", borderRadius: 5}} />
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: 5}} />
                </div>
                <div data-name={"Key Page 3"} style={{width: 84, height: 160, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "12px 8px 8px 8px"}}>
                  <div style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 5}} />
                  <div style={{alignSelf: "stretch", height: 8, position: "relative", flexShrink: 0, background: "#CDCCD5", borderRadius: 3}} />
                  <div style={{width: 44, height: 8, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 3}} />
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "#E28F40", borderRadius: 5}} />
                </div>
              </div>
              <div data-name={"Plan Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"B"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"引導式操作"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"選這個 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"選這個"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"一步一問，穩，多 2 步。熟手會嫌慢。"}</div>
              <div data-name={"Metrics"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div data-name={"Metric Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "5px 10px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"難度　中"}</div>
                </div>
                <div data-name={"Metric Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "5px 10px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"5 步完成"}</div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
            <div data-name={"Decision Header"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 0px 0px 4px"}}>
              <div style={{width: 12, height: 12, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"選一個方案進入開發"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"決定後會留在決策紀錄"}</div>
            </div>
            <div data-name={"Evidence Columns"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
              <div data-name={"依據 Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"依據"}</div>
                  <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"初測 5 位裡，4 位卡在「選藥」這一步。A、B 都處理這個卡點。"}</div>
              </div>
              <Column1 />
            </div>
            <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", justifyContent: "flex-end"}}>
              <div data-name={"駁回 Button"} style={{height: 44, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"駁回"}</div>
              </div>
              <div data-name={"修改 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
              </div>
              <div data-name={"採納方案 A Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"採納方案 A"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"研究做完了。多數人卡在「選藥」，我請設計大師各畫一種解法。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"先看方案"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"兩個方案放在左邊，等你選。A 快、B 穩，差在長輩會不會漏看劑量。"}</div>
          </div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"設計大師・交出 2 個方案，已交叉檢查"}</div>
          <div data-name={"Composer"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "0px 2px 8px 0px #18171C0D, inset 0 0 0 1px #D9D9D9", display: "flex", flexDirection: "row", alignItems: "center", padding: "6px 6px 6px 18px"}}>
            <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"說說要改什麼…"}</div>
            <div data-name={"Mic Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <MicIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
