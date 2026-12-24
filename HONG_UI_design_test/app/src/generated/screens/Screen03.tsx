import { ArrowLeft as ArrowLeftIcon, ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, ChevronRight as ChevronRightIcon, CornerDownLeft as CornerDownLeftIcon, File as FileIcon, Image as ImageIcon, Link as LinkIcon, Mic as MicIcon, Plus as PlusIcon } from 'lucide-react'

export default function Screen03() {
  return (
    <div data-name={"反問補齊需求"} style={{width: 1440, height: 837, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <div data-name={"Top Bar"} style={{alignSelf: "stretch", height: 65, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 24px"}}>
        <div data-name={"Logo"} style={{width: 260, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
          <div data-name={"Logo Mark"} style={{width: 28, height: 28, position: "relative", flexShrink: 0}}>
            <svg style={{position: "absolute", left: 5, top: 6, width: 18, height: 18}} viewBox="0 0 18 18" overflow="visible"><path d="M 18.00 9.00 A 9.0 9.0 0 0 0 0.00 9.00 L 9.0 9.0 Z" fill="var(--brand-primary)" /></svg>
            <div style={{position: "absolute", left: 1, top: 15, width: 26, height: 2, background: "var(--text-primary)", borderRadius: 1}} />
          </div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"ProdVigator"}</div>
        </div>
        <div data-name={"Stage Rail"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center"}}>
          <div data-name={"Current Station"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 4px"}}>
            <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
          </div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"需求"}</div>
          <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#18171C29"}} />
          <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究"}</div>
          <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#18171C29"}} />
          <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"設計"}</div>
          <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#18171C29"}} />
          <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"開發"}</div>
          <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#18171C29"}} />
          <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"測試"}</div>
        </div>
        <div data-name={"Meta"} style={{width: 260, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center", justifyContent: "flex-end"}}>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"已儲存"}</div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"版本紀錄"}</div>
        </div>
      </div>
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <div data-name={"Project Nav"} style={{width: 232, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset -1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "16px 14px"}}>
          <div data-name={"Nav Label"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "space-between", padding: "0px 0px 6px 4px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"目前專案"}</div>
            <div data-name={"Collapse Sidebar Button"} style={{width: 28, height: 28, position: "relative", flexShrink: 0, borderRadius: 8, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <svg style={{width: 16, height: 16, position: "relative", flexShrink: 0}} viewBox="0 0 24 24" fill="none"><path d="M6 4h12a4 4 0 0 1 4 4v8a4 4 0 0 1-4 4h-12a4 4 0 0 1-4-4v-8a4 4 0 0 1 4-4z m1.5 5v6" stroke="var(--text-secondary)" strokeWidth={1.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
            </div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・等你回覆"}</div>
            </div>
          </div>
          <div data-name={"Nav 專案總覽"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"專案總覽"}</div>
          </div>
          <div data-name={"Nav 產品需求"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"產品需求"}</div>
          </div>
          <div data-name={"Nav 研究中心"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究中心"}</div>
          </div>
          <div data-name={"Nav 設計方案"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"設計方案"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"產品需求"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"管理大師從對話整理的草稿・還缺 1 項"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Requirement Draft"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", padding: "22px 0px"}}>
            <div data-name={"Card Header"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 24px 8px 24px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 700, whiteSpace: "pre"}}>{"需求草稿"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"草稿・已自動儲存"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"想解決的問題"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"長輩拿藥回家，查不到「這顆怎麼吃」"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "14px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"目標客群"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"還沒說"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"補"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"現有替代方案"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"問藥師、看藥袋、請子女上網查"}</div>
              <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"需求假設"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"長輩願意自己查，而且 3 步內要查到用法"}</div>
              <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"商業假設"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"社區藥局願意付費導入"}</div>
              <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"研究方法"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"5 位真人訪談，加上競品整理"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Field Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "13px 24px"}}>
              <div style={{width: 112, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"判定條件"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"5 位裡至少 3 位提到查藥困難，才往下做"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"改"}</div>
            </div>
            <div data-name={"Card Footer"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "14px 24px 0px 24px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"回答右邊那一題，就能開始研究。跳過的話，我先假設並標成 AI 推測。"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Start Research Button Disabled"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#AEADB8", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"就照這樣開始"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Imported Sources"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "22px 24px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 700, whiteSpace: "pre"}}>{"已分析檔案"}</div>
            <div data-name={"File Chips"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 16px 10px 10px"}}>
                <div data-name={"File Icon"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <FileIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                </div>
                <div data-name={"File Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"門診訪談筆記.docx"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"3 位長輩・24 KB"}</div>
                </div>
              </div>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 16px 10px 10px"}}>
                <div data-name={"File Icon"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <ImageIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                </div>
                <div data-name={"File Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"藥袋照片.jpg"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"2 張"}</div>
                </div>
              </div>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 16px 10px 10px"}}>
                <div data-name={"File Icon"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <LinkIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                </div>
                <div data-name={"File Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"Mobile01 討論串"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"網址"}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{width: 300, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"想做一個幫長輩查藥怎麼吃的 app。我媽每次拿藥回來都搞不清楚劑量。"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"收到。訪談筆記和藥袋照片我先當成機敏資料，只在你們的環境裡處理。"}</div>
            <div data-name={"Question Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "0px 0px 0px 0px #00000000, inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Question Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你回答"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"第 2 題，共 3 題"}</div>
                <ChevronLeftIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                <ChevronRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Question Title"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 6px 0px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"主要使用者是誰？"}</div>
              </div>
              <div data-name={"Choice Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--text-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div data-name={"Radio"} style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--text-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: "50%"}} />
                </div>
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"長輩自己"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"65 歲以上，自己管藥"}</div>
                </div>
              </div>
              <div data-name={"Choice Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 1.5px var(--border-strong)", borderRadius: "50%"}} />
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"照顧長輩的子女"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"幫爸媽拿藥、提醒吃藥"}</div>
                </div>
              </div>
              <div data-name={"Choice Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 1.5px var(--border-strong)", borderRadius: "50%"}} />
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"兩個都是"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"先做長輩，子女可以代設"}</div>
                </div>
              </div>
              <div data-name={"Other Answer"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 14px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"其他答案…"}</div>
              </div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"略過 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"略過"}</div>
                </div>
                <div data-name={"下一題 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"下一題"}</div>
                </div>
              </div>
            </div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"正在找競品"}</div>
                <div data-name={"Spinner"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 2px #18171C24", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 13.58 4.61 A 7.0 7.0 0 0 0 3.50 0.94 L 4.48 2.64 A 5.04 5.04 0 0 1 11.74 5.28 Z" fill="var(--brand-primary)" /></svg>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
