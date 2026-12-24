import { ArrowLeft as ArrowLeftIcon, ArrowLeftRight as ArrowLeftRightIcon, ArrowRight as ArrowRightIcon, Check as CheckIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, ChevronRight as ChevronRightIcon, CornerDownLeft as CornerDownLeftIcon, MessagesSquare as MessagesSquareIcon, Mic as MicIcon, Plus as PlusIcon, Share as ShareIcon, X as XIcon } from 'lucide-react'
import TopBar1 from '../shared/TopBar1'

export default function Screen06() {
  return (
    <div data-name={"Persona 辯論（合併版・單卡）"} style={{width: 1440, height: 1898, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar1 />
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・等你決定先服務誰"}</div>
            </div>
          </div>
          <div data-name={"Nav 專案總覽"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"專案總覽"}</div>
          </div>
          <div data-name={"Nav 產品需求"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"產品需求"}</div>
          </div>
          <div data-name={"Nav 研究中心"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"研究中心"}</div>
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
              <div data-name={"Title Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"Persona AI模擬辯論"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"6 個人設來自社群痛點・3 輪 12 則發言・全部是 AI 推測"}</div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Report Entry"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: "24px 28px"}}>
            <div data-name={"Entry Top"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
              <div data-name={"Entry Icon"} style={{width: 56, height: 56, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 16, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <MessagesSquareIcon size={26} style={{width: 26, height: 26, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
              </div>
              <div data-name={"Entry Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"Persona 辯論結果"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"3 題・6 個人設・3 輪 12 則發言"}</div>
              </div>
              <ChevronRightIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"第 1 題「長輩會自己拍藥袋查藥嗎？」：正方 7 則、反方 5 則，獨居阿姨第 3 輪被說動。"}</div>
            <div data-name={"Entry Bottom"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div data-name={"Entry Tag"} style={{height: 30, position: "relative", flexShrink: 0, background: "#00000000", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"全部是 AI 推測"}</div>
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"開啟報告 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 18px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"開啟報告"}</div>
                <ArrowRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
              </div>
            </div>
          </div>
          <div data-name={"Simulation Notice"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "12px 16px"}}>
            <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"模擬結果只是假設，不會進入概念書的「證據」欄，會轉成要去問真人的問題。"}</div>
          </div>
        </div>
      </div>
      <div style={{position: "absolute", left: 0, top: 0, width: 1440, height: 1898, background: "#18171C80"}} />
      <div data-name={"Report Modal"} style={{position: "absolute", left: 116, top: 48, width: 1208, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "0px 24px 64px 0px #18171C4D", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
        <div data-name={"Modal Header"} style={{alignSelf: "stretch", height: 68, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 16px 0px 24px"}}>
          <div data-name={"Modal Icon"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
            <MessagesSquareIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
          </div>
          <div data-name={"Modal Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"Persona 辯論結果"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"3 題・6 個人設・3 輪 12 則發言・全部是 AI 推測"}</div>
          </div>
          <div data-name={"Version Select"} style={{height: 34, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"v1"}</div>
            <ChevronDownIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
          </div>
          <div data-name={"匯出 Button"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
            <ShareIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
          </div>
          <div data-name={"關閉 Button"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
            <XIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
          </div>
        </div>
        <div data-name={"Modal Body"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
          <div data-name={"Report Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
            <div data-name={"Simulation Notice"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "12px 16px"}}>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"模擬結果只是假設，建議要找請真人填問卷或是訪談真人來驗證。"}</div>
            </div>
            <div data-name={"Two Kinds Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
              <div data-name={"Question Band"} style={{alignSelf: "stretch", height: 72, position: "relative", flexShrink: 0, background: "var(--action-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFFB3", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 1 題，共 3 題"}</div>
                <div data-name={"Question Slot"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"長輩會自己拍藥袋查藥嗎？"}</div>
                </div>
                <div data-name={"Question Nav"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <ChevronLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "#FFFFFFB3"}} />
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                </div>
              </div>
              <div data-name={"Camps"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Left Camp"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-selected)", display: "flex", flexDirection: "column", gap: 16, alignItems: "center", padding: "24px 24px 28px 24px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 30, fontWeight: 800, whiteSpace: "pre"}}>{"自己查"}</div>
                  <div style={{alignSelf: "stretch", height: 188, position: "relative", flexShrink: 0, background: "url('/images/camp-self.png') center / cover no-repeat", borderRadius: 16, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
                  <div data-name={"Camp Count"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"正方觀點 7 則"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"會，拍一下就好"}</div>
                  </div>
                  <div data-name={"Camp Members"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"同"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"同住兒子"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"38 歲・第 1 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「拍照我爸會，他每天都在 LINE 傳照片。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 Dcard 原文 2 則"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"務"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"務實藥師"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"連鎖藥局・第 1 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「拍藥袋比打藥名實際，藥袋上的資訊最完整。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 Mobile01 原文 1 則"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"獨"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"68 歲・第 3 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「拍一下就好的話，我會。可是字要大。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 PTT 原文 1 則"}</div>
                          <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                            <ArrowLeftRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                            <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 3 輪被說動"}</div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <div data-name={"Right Camp"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", display: "flex", flexDirection: "column", gap: 16, alignItems: "center", padding: "24px 24px 28px 24px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 30, fontWeight: 800, whiteSpace: "pre"}}>{"等人幫"}</div>
                  <div style={{alignSelf: "stretch", height: 188, position: "relative", flexShrink: 0, background: "url('/images/camp-wait.png') center / cover no-repeat", borderRadius: 16, boxShadow: "inset 0 0 0 1.5px #AEADB8", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}} />
                  <div data-name={"Camp Count"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"反方觀點 5 則"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"不會，怕拍錯沒人負責"}</div>
                  </div>
                  <div data-name={"Camp Members"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, outline: "1.5px dashed #85848E", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"等"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"等孫奶奶"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"81 歲・第 1 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「名字都英文，我只認顏色，手機我不會查。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 PTT 原文 3 則"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, outline: "1.5px dashed #85848E", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"謹"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"謹慎藥師"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"社區藥局・第 2 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「辨識錯了誰負責？藥不能有差不多。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 Mobile01 原文 1 則"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Camp Member"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 12}}>
                      <div data-name={"Persona Avatar"} style={{width: 40, height: 40, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, outline: "1.5px dashed #85848E", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"代"}</div>
                      </div>
                      <div data-name={"Member Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                        <div data-name={"Member Name"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"代拿女兒"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"34 歲・第 2 輪"}</div>
                        </div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「我爸不會自己裝 app，要我先幫他設定好。」"}</div>
                        <div data-name={"Member Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"出自 Dcard 原文 1 則"}</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div data-name={"Topic Body"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "22px 24px 20px 24px"}}>
                <div data-name={"Side Split"} style={{alignSelf: "stretch", height: 42, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-end"}}>
                  <div data-name={"Pro Side"} style={{width: 413, height: 34, position: "relative", flexShrink: 0, background: "#FCEBD9", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 18px 0px 52px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"正方"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"會，拍一下就好"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"7 則"}</div>
                    <div data-name={"Side Icon"} style={{position: "absolute", left: -2, top: -8, width: 42, height: 42, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={21} style={{width: 21, height: 21, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div data-name={"Con Side"} style={{width: 295, height: 34, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 52px 0px 18px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"5 則"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"不會，怕拍錯沒人負責"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"反方"}</div>
                    <div data-name={"Side Icon"} style={{position: "absolute", left: 255, top: -8, width: 42, height: 42, background: "#85848E", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <XIcon size={21} style={{width: 21, height: 21, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                </div>
                <div data-name={"Side Standings"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
                  <div data-name={"Standing Group"} style={{width: 380, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"站在正方的發言"}</div>
                    <div data-name={"Standing People"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "flex-start"}}>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"同"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"同住兒子"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"3 則"}</div>
                        </div>
                      </div>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"務"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"務實藥師"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"2 則"}</div>
                        </div>
                      </div>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"獨"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"2 則・第 3 輪被說動"}</div>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div data-name={"Standing Group"} style={{width: 328, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-end"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"站在反方的發言"}</div>
                    <div data-name={"Standing People"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "flex-start"}}>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px #85848E", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"等孫奶奶"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"2 則"}</div>
                        </div>
                      </div>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px #85848E", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"謹"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"謹慎藥師"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"2 則"}</div>
                        </div>
                      </div>
                      <div data-name={"Standing Person"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <div data-name={"Persona Avatar"} style={{width: 32, height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, boxShadow: "inset 0 0 0 1.5px #85848E", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#85848E", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"代"}</div>
                        </div>
                        <div data-name={"Person Info"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"代拿女兒"}</div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"1 則"}</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"辯論後正方略多，但兩個前提沒談攏：字要夠大、辨識錯了要有人覆核。"}</div>
              </div>
              <div data-name={"Versus Badge"} style={{position: "absolute", left: 358, top: 218, width: 56, height: 56, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "0px 3px 10px 0px #18171C1F, inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"VS"}</div>
              </div>
            </div>
            <div data-name={"Simulation Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
              <div data-name={"Stance Spectrum"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"立場光譜：長輩會自己拍藥袋查藥嗎？"}</div>
                <div data-name={"Stance Chart"} style={{width: 256, height: 118, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 56, top: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"反對"}</div>
                  <div style={{position: "absolute", left: 120, top: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"中立"}</div>
                  <div style={{position: "absolute", left: 184, top: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"支持"}</div>
                  <div style={{position: "absolute", left: 0, top: 30, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
                  <div style={{position: "absolute", left: 56, top: 40, width: 152, height: 1, background: "#18171C1F"}} />
                  <div style={{position: "absolute", left: 132, top: 35, width: 1, height: 11, background: "#18171C40"}} />
                  <div style={{position: "absolute", left: 90, top: 39, width: 46, height: 3, background: "var(--brand-primary)", borderRadius: 2}} />
                  <div style={{position: "absolute", left: 85, top: 35, width: 11, height: 11, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 2px #85848E", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 130, top: 34, width: 13, height: 13, background: "var(--brand-primary)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 220, top: 31, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"+60"}</div>
                  <div style={{position: "absolute", left: 0, top: 62, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"代拿女兒"}</div>
                  <div style={{position: "absolute", left: 56, top: 72, width: 152, height: 1, background: "#18171C1F"}} />
                  <div style={{position: "absolute", left: 132, top: 67, width: 1, height: 11, background: "#18171C40"}} />
                  <div style={{position: "absolute", left: 151, top: 71, width: 30, height: 3, background: "var(--brand-primary)", borderRadius: 2}} />
                  <div style={{position: "absolute", left: 146, top: 67, width: 11, height: 11, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 2px #85848E", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 175, top: 66, width: 13, height: 13, background: "var(--brand-primary)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 220, top: 63, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"+40"}</div>
                  <div style={{position: "absolute", left: 0, top: 94, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"謹慎藥師"}</div>
                  <div style={{position: "absolute", left: 56, top: 104, width: 152, height: 1, background: "#18171C1F"}} />
                  <div style={{position: "absolute", left: 132, top: 99, width: 1, height: 11, background: "#18171C40"}} />
                  <div style={{position: "absolute", left: 147, top: 103, width: 31, height: 3, background: "var(--brand-primary)", borderRadius: 2}} />
                  <div style={{position: "absolute", left: 173, top: 99, width: 11, height: 11, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 2px #85848E", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 141, top: 98, width: 13, height: 13, background: "var(--brand-primary)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 220, top: 95, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"−40"}</div>
                </div>
                <div data-name={"Stance Legend"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 2px #85848E", borderRadius: "50%"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"辯論前"}</div>
                  <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: "50%"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"辯論後"}</div>
                </div>
                <div data-name={"Shift Summary"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"誰改變了立場？"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"獨居阿姨從反對移到中立：聽到「拍藥袋就好，不用打字」後軟化。謹慎藥師反而退了一步，擔心辨識錯了沒人負責。"}</div>
                </div>
              </div>
              <div data-name={"Result Side"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start"}}>
                <div data-name={"Both Agree"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "20px 22px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"兩邊都同意"}</div>
                  <div data-name={"Agree Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"字要大、步驟要少"}</div>
                  </div>
                  <div data-name={"Agree Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"打藥名行不通，要能拍藥袋"}</div>
                  </div>
                </div>
                <div data-name={"Spot Check"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 18}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"抽查：這句像真人說的嗎？"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"「白色的有三顆，我只能靠顏色跟藥袋認。」— 獨居阿姨"}</div>
                  <div data-name={"Spot Check Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div data-name={"像 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"像"}</div>
                    </div>
                    <div data-name={"不像 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"不像"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"已抽 6 句，像 5 句"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Other Questions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "20px 24px"}}>
              <div data-name={"Other Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 6px 0px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"其他發言選邊站"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"橘＝正方　灰＝反方"}</div>
              </div>
              <div data-name={"Question Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 14, alignItems: "center", padding: "12px 0px"}}>
                <div data-name={"Row Label"} style={{width: 96, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 2 題"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"認藥的時候"}</div>
                </div>
                <div data-name={"Left Option"} style={{width: 150, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看藥名"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"4 則"}</div>
                </div>
                <div data-name={"Split Bar"} style={{flex: "1 1 0", minWidth: 0, height: 10, position: "relative", display: "flex", flexDirection: "row", gap: 3, alignItems: "flex-start"}}>
                  <div style={{width: 88, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 5}} />
                  <div style={{flex: "1 1 0", minWidth: 0, height: 10, position: "relative", background: "#AEADB8", borderRadius: 5}} />
                </div>
                <div data-name={"Right Option"} style={{width: 170, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"8 則"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看顏色和形狀"}</div>
                </div>
              </div>
              <div data-name={"Question Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "center", padding: "12px 0px"}}>
                <div data-name={"Row Label"} style={{width: 96, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 3 題"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"吃錯的時候"}</div>
                </div>
                <div data-name={"Left Option"} style={{width: 150, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"自己上網查"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"5 則"}</div>
                </div>
                <div data-name={"Split Bar"} style={{flex: "1 1 0", minWidth: 0, height: 10, position: "relative", display: "flex", flexDirection: "row", gap: 3, alignItems: "flex-start"}}>
                  <div style={{width: 110, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 5}} />
                  <div style={{flex: "1 1 0", minWidth: 0, height: 10, position: "relative", background: "#AEADB8", borderRadius: 5}} />
                </div>
                <div data-name={"Right Option"} style={{width: 170, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"7 則"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"不敢動，等藥師"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Debate Outcome"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
              <div data-name={"Still Split"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "20px 22px"}}>
                <div data-name={"Split Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"沒談攏，轉成待驗證假設"}</div>
                  <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"模擬"}</div>
                  </div>
                </div>
                <div data-name={"Split Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"辨識錯了，誰負責？"}</div>
                  <div data-name={"Add To Plan"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 10px"}}>
                    <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"加入專家問卷"}</div>
                  </div>
                </div>
                <div data-name={"Split Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"等人幫的人，願意被教一次嗎？"}</div>
                  <div data-name={"Add To Plan"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 10px"}}>
                    <ArrowRightIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"加入訪談大綱"}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"6 個人設吵完 3 輪了。正方 7 則，反方 5 則。"}</div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"獨居阿姨第 3 輪換邊：聽到「拍一下就好」，她說她會。"}</div>
              <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
                <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"兩邊都有道理，那先做哪邊？"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"自己查的這邊，拍藥袋就能解。等人幫的那邊要有人代設，我建議放後續。先選服務誰，再勾要驗證的假設："}</div>
              <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                  <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
                </div>
                <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"產品先服務哪一種人？"}</div>
                </div>
                <div data-name={"Camp Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--action-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 6px var(--action-primary)", borderRadius: "50%"}} />
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"自己查的人"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"正方 7 則・拍藥袋就能解"}</div>
                  </div>
                </div>
                <div data-name={"Camp Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 1.5px var(--border-strong)", borderRadius: "50%"}} />
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"等人幫的人"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"反方 5 則・要有人代設，建議放後續"}</div>
                  </div>
                </div>
                <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "12px 0px 0px 0px"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"哪些假設要排進驗證？"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"已選 2 / 4 個"}</div>
                </div>
                <div data-name={"Hypothesis Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--action-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "10px 12px"}}>
                  <div data-name={"Checkbox Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "1px 0px 0px 0px"}}>
                    <div data-name={"Checkbox"} style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"長輩會願意自己拍藥袋查藥"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"出自獨居阿姨的轉變・排進訪談大綱"}</div>
                  </div>
                </div>
                <div data-name={"Hypothesis Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "10px 12px"}}>
                  <div data-name={"Checkbox Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "1px 0px 0px 0px"}}>
                    <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 6, boxShadow: "inset 0 0 0 1.5px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}} />
                  </div>
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"子女代設一次，長輩就能自己用"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"出自代拿女兒的發言・排進訪談大綱"}</div>
                  </div>
                </div>
                <div data-name={"Hypothesis Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--action-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "10px 12px"}}>
                  <div data-name={"Checkbox Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "1px 0px 0px 0px"}}>
                    <div data-name={"Checkbox"} style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"辨識錯了，要有藥師覆核"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"出自謹慎藥師的退讓・排進專家問卷"}</div>
                  </div>
                </div>
                <div data-name={"Hypothesis Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "10px 12px"}}>
                  <div data-name={"Checkbox Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "1px 0px 0px 0px"}}>
                    <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 6, boxShadow: "inset 0 0 0 1.5px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}} />
                  </div>
                  <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"字放大、3 步內查到才會持續用"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"出自獨居阿姨、代拿女兒・排進訪談大綱"}</div>
                  </div>
                </div>
                <div data-name={"Unverified Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "8px 4px 4px 4px"}}>
                  <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒驗證"}</div>
                    <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                    </div>
                  </div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"六個人設都是模擬出來的，結論要靠真人確認。"}</div>
                </div>
                <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "4px 0px 0px 0px"}}>
                  <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 14px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"直接產出產品計劃"}</div>
                  </div>
                  <div data-name={"排進驗證 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"用問卷進行假設驗證"}</div>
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
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"Persona 辯論跑完 3 輪"}</div>
                  <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
