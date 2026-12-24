import { ArrowLeft as ArrowLeftIcon, ArrowRight as ArrowRightIcon, Check as CheckIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, ChevronRight as ChevronRightIcon, CornerDownLeft as CornerDownLeftIcon, FileText as FileTextIcon, Mic as MicIcon, Plus as PlusIcon, RotateCcw as RotateCcwIcon, Share as ShareIcon, Smartphone as SmartphoneIcon, Tablet as TabletIcon } from 'lucide-react'
import TopBar3 from '../shared/TopBar3'

export default function Screen13() {
  return (
    <div data-name={"產出原型：可互動 HTML"} style={{width: 1440, height: 1265, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・原型做好了，等你確認"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"可互動原型"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"用提案 A 暖陽大字做的・9 個畫面・22 個可以點的地方"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"File Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 14, alignItems: "center", padding: "14px 18px"}}>
            <div data-name={"File Icon"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <FileTextIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
            </div>
            <div data-name={"File Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"藥問就問-原型-v1.html"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"單一 HTML 檔・412 KB・不用安裝，手機瀏覽器就能開"}</div>
            </div>
            <div data-name={"複製連結 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"複製連結"}</div>
            </div>
            <div data-name={"下載 HTML Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"下載 HTML"}</div>
            </div>
          </div>
          <div data-name={"Prototype Workspace"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
            <div data-name={"Screen List"} style={{width: 204, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "18px 10px"}}>
              <div data-name={"List Head"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 8px 4px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"畫面 9 個"}</div>
              </div>
              <div data-name={"Group Label"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 8px 4px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"主流程"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"1"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"拍藥袋"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"2"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"拍照中"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"3"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"辨識結果"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"4"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"問藥師"}</div>
              </div>
              <div data-name={"Group Label"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 8px 4px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"每天用"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"5"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"今日用藥"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"6"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"吃藥提醒"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"7"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"用藥紀錄"}</div>
              </div>
              <div data-name={"Group Label"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 8px 4px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"設定"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"8"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"字級調整"}</div>
              </div>
              <div data-name={"Screen Item"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 8px"}}>
                <div style={{width: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"9"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"家人代設"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"只有畫面"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Preview Stage"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "center", padding: "14px 16px 18px 16px"}}>
              <div data-name={"Preview Toolbar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div data-name={"Device Toggle"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 2, alignItems: "flex-start", padding: 3}}>
                  <div data-name={"Phone Option"} style={{height: 28, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 10px"}}>
                    <SmartphoneIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"手機"}</div>
                  </div>
                  <div data-name={"Tablet Option"} style={{height: 28, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 10px"}}>
                    <TabletIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"平板"}</div>
                  </div>
                </div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Restart"} style={{height: 34, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 6px"}}>
                  <RotateCcwIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"從頭走一次"}</div>
                </div>
              </div>
              <div data-name={"Prototype Phone"} style={{width: 234, height: 480, position: "relative", flexShrink: 0, background: "#FFF4E6", borderRadius: 36, boxShadow: "inset 0 0 0 5px #29262F", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "30px 20px 21px 20px", overflow: "hidden"}}>
                <div data-name={"Back Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <ChevronLeftIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "#3A2A1A"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"辨識結果"}</div>
                </div>
                <div data-name={"Pill Photo"} style={{alignSelf: "stretch", height: 117, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 24, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div data-name={"Capsule"} style={{width: 87, height: 36, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#E8742A"}} />
                    <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#FFD9B8"}} />
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 29, fontWeight: 800, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"脈優 5mg"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"降血壓・早餐後吃 1 顆"}</div>
                <div data-name={"Confidence Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center"}}>
                  <div data-name={"Confidence Pill"} style={{position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #E8742A", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "5px 12px"}}>
                    <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#E8742A"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"有 92% 把握"}</div>
                  </div>
                </div>
                <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Ask Pharmacist Button"} style={{alignSelf: "stretch", height: 57, position: "relative", flexShrink: 0, background: "#E8742A", borderRadius: 1499, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"請藥師確認"}</div>
                </div>
                <div data-name={"Add Button"} style={{alignSelf: "stretch", height: 45, position: "relative", flexShrink: 0, borderRadius: 1499, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"加入今日用藥"}</div>
                </div>
                <div style={{position: "absolute", left: 17, top: 342, width: 200, height: 63, borderRadius: 999, outline: "2px dashed #29262F", outlineOffset: -2, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Hotspot Badge 1"} style={{position: "absolute", left: 205, top: 331, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                </div>
                <div style={{position: "absolute", left: 17, top: 411, width: 200, height: 51, borderRadius: 999, outline: "2px dashed #29262F", outlineOffset: -2, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Hotspot Badge 2"} style={{position: "absolute", left: 205, top: 400, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                </div>
                <div style={{position: "absolute", left: 17, top: 27, width: 91, height: 28, borderRadius: 10, outline: "2px dashed #29262F", outlineOffset: -2, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Hotspot Badge 3"} style={{position: "absolute", left: 96, top: 16, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                </div>
              </div>
              <div data-name={"Pager"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <ChevronLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"3 / 9　辨識結果"}</div>
                <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"虛線框是可以點的地方"}</div>
            </div>
            <div data-name={"Inspector"} style={{width: 228, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start"}}>
              <div data-name={"Hotspot List"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"這一頁可以點 3 個地方"}</div>
                <div data-name={"Hotspot Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Hotspot Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                  </div>
                  <div data-name={"Hotspot Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"請藥師確認"}</div>
                    <div data-name={"Target"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                      <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"去「4 問藥師」"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Hotspot Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Hotspot Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                  </div>
                  <div data-name={"Hotspot Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"加入今日用藥"}</div>
                    <div data-name={"Target"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                      <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"去「5 今日用藥」"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Hotspot Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Hotspot Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                  </div>
                  <div data-name={"Hotspot Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"返回"}</div>
                    <div data-name={"Target"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                      <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"回「1 拍藥袋」"}</div>
                    </div>
                  </div>
                </div>
              </div>
              <div data-name={"Sample Data"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Sample Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"這頁的資料"}</div>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"示範資料"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"辨識結果固定回「脈優 5mg・有 92% 把握」，還沒接真的辨識。"}</div>
              </div>
              <div data-name={"Click Path"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"主流程"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"拍藥袋 → 拍照中 → 辨識結果 → 問藥師"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"4 個畫面・點 3 下走完"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Coverage"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", padding: "20px 24px 12px 24px"}}>
            <div data-name={"Coverage Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 10px 0px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"概念書的 MVP 功能，原型都做了嗎？"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"6 項裡 4 項點得動"}</div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"拍藥袋辨識"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"畫面 1–3"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"點得動"}</div>
              </div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"藥師覆核"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"畫面 4"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"點得動"}</div>
              </div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"今日用藥與提醒"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"畫面 5–7"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"點得動"}</div>
              </div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"字級調整"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"畫面 8"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"點得動"}</div>
              </div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"家人代設"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"畫面 9"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"只有畫面，還不能點"}</div>
              </div>
            </div>
            <div data-name={"Coverage Row"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
              <div style={{width: 200, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"真實藥袋辨識"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"沒有對應畫面"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"用示範資料代替"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"原型做好了：用提案 A 暖陽大字，9 個畫面串成一個 HTML 檔，按鈕都點得動。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"資料是示範用的：不管拍什麼，辨識結果都會回「脈優 5mg」，測試時才能走完整個流程。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"家人代設那頁可以點嗎？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"還不行，那頁只有畫面。要先做的話跟我說，大約多 2 個畫面。"}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"拿這個原型去找長輩測試？"}</div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"會進到「1→100 做測試」，先約 5 位長輩走一次主流程。"}</div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                </div>
                <div data-name={"送去測試 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"送去測試"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"開發大師"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"HTML 原型已產出"}</div>
                <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
