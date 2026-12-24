import { ArrowLeft as ArrowLeftIcon, Camera as CameraIcon, Check as CheckIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, CornerDownLeft as CornerDownLeftIcon, Mic as MicIcon, Phone as PhoneIcon, Pill as PillIcon, Plus as PlusIcon, Share as ShareIcon } from 'lucide-react'
import TopBar2 from '../shared/TopBar2'

export default function Screen12() {
  return (
    <div data-name={"產出原型：選視覺提案"} style={{width: 1440, height: 1456, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・等你選視覺提案"}</div>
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
          <div data-name={"Nav 設計方案"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"設計方案"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"產出原型：選一個視覺提案"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"3 個提案・每個 3 張關鍵畫面・照概念書的 MVP 範圍畫"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Key Screen Guide"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "10px 16px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"每個提案都畫這 3 張"}</div>
            <div data-name={"Guide Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 12px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"1 拍藥袋"}</div>
            </div>
            <div data-name={"Guide Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 12px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"2 辨識結果"}</div>
            </div>
            <div data-name={"Guide Pill"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 12px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"3 今日用藥"}</div>
            </div>
            <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"出自概念書 MVP 範圍"}</div>
          </div>
          <div data-name={"Proposal A"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 2px var(--brand-primary)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Proposal Info"} style={{width: 228, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "22px 20px 20px 24px"}}>
              <div data-name={"Proposal Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"提案 A"}</div>
                <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 建議"}</div>
                </div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"暖陽大字"}</div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"暖色、大圓鈕，像家人陪你看藥袋。三套裡字最大。"}</div>
              <div data-name={"Palette"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#FFF4E6", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#E8742A", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#3A2A1A", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#FFD9B8", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
              </div>
              <div data-name={"Specs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"內文字級"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"22 pt"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"文字對比"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"12 : 1"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"查到藥"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"2 步"}</div>
                </div>
              </div>
              <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"已選這個 Button"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"已選這個"}</div>
              </div>
            </div>
            <div data-name={"Key Screens"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", gap: 18, alignItems: "flex-start", justifyContent: "center", padding: "20px 16px 16px 16px"}}>
              <div data-name={"Key Screen 1"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone A1"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#FFF4E6", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"早安，陳阿姨"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.25, textAlign: "center", whiteSpace: "pre-wrap"}}>{"拍藥袋，\n就知道怎麼吃"}</div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Camera Button"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Camera Circle"} style={{width: 86, height: 86, position: "relative", flexShrink: 0, background: "#E8742A", borderRadius: 999, boxShadow: "0px 6px 14px 0px #E8742A55", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CameraIcon size={36} style={{width: 36, height: 36, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"按這裡拍照"}</div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Today Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 16, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center", padding: "8px 10px"}}>
                    <PillIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#E8742A"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"今天要吃 3 種藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"1 拍藥袋"}</div>
              </div>
              <div data-name={"Key Screen 2"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone A2"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#FFF4E6", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div data-name={"Back Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                    <ChevronLeftIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#3A2A1A"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"辨識結果"}</div>
                  </div>
                  <div data-name={"Pill Photo"} style={{alignSelf: "stretch", height: 78, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 16, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Capsule"} style={{width: 58, height: 24, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#E8742A"}} />
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#FFD9B8"}} />
                    </div>
                  </div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 19, fontWeight: 800, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"脈優 5mg"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 500, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"降血壓・早餐後吃 1 顆"}</div>
                  <div data-name={"Confidence Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center"}}>
                    <div data-name={"Confidence Pill"} style={{position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #E8742A", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 8px"}}>
                      <CheckIcon size={9} style={{width: 9, height: 9, position: "relative", flexShrink: 0, color: "#E8742A"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 700, whiteSpace: "pre"}}>{"有 92% 把握"}</div>
                    </div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Ask Pharmacist Button"} style={{alignSelf: "stretch", height: 38, position: "relative", flexShrink: 0, background: "#E8742A", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"請藥師確認"}</div>
                  </div>
                  <div data-name={"Add Button"} style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"加入今日用藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"2 辨識結果"}</div>
              </div>
              <div data-name={"Key Screen 3"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone A3"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#FFF4E6", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"今日用藥"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, textAlign: "center", whiteSpace: "pre-wrap"}}>{"3 種・已經吃 1 種"}</div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 16, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#E8742A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"早上"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"脈優"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"早餐後 1 顆"}</div>
                    </div>
                    <div data-name={"Done Mark"} style={{width: 16, height: 16, position: "relative", flexShrink: 0, background: "#E8742A", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={10} style={{width: 10, height: 10, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 16, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#E8742A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"中午"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"庫魯化"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"午餐後 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #8A6F55", borderRadius: "50%"}} />
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 16, boxShadow: "inset 0 0 0 1px #F1DEC6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#E8742A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"睡前"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"冠脂妥"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#8A6F55", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"睡前 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #8A6F55", borderRadius: "50%"}} />
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Call Pharmacist Button"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1.5px #E8742A", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <PhoneIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#E8742A"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#3A2A1A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"問林藥師"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"3 今日用藥"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Proposal B"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Proposal Info"} style={{width: 228, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "22px 20px 20px 24px"}}>
              <div data-name={"Proposal Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"提案 B"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"診所清爽"}</div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"白底青綠、資訊排得整齊，像藥局給的用藥說明單。"}</div>
              <div data-name={"Palette"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#F3F8F9", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#0F8B8D", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#12303A", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#CFE9EA", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
              </div>
              <div data-name={"Specs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"內文字級"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"18 pt"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"文字對比"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"13 : 1"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"查到藥"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"3 步"}</div>
                </div>
              </div>
              <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"選這個 Button"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"選這個"}</div>
              </div>
            </div>
            <div data-name={"Key Screens"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", gap: 18, alignItems: "flex-start", justifyContent: "center", padding: "20px 16px 16px 16px"}}>
              <div data-name={"Key Screen 1"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone B1"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#F3F8F9", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"早安，陳阿姨"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.25, whiteSpace: "pre-wrap"}}>{"拍藥袋，\n就知道怎麼吃"}</div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Scan Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "column", gap: 8, alignItems: "center", padding: 10}}>
                    <div data-name={"Viewfinder"} style={{alignSelf: "stretch", height: 64, position: "relative", flexShrink: 0, background: "#F3F8F9", borderRadius: 6, outline: "1px dashed #0F8B8D", outlineOffset: -1, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CameraIcon size={22} style={{width: 22, height: 22, position: "relative", flexShrink: 0, color: "#0F8B8D"}} />
                    </div>
                    <div data-name={"Scan Button"} style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#0F8B8D", borderRadius: 8, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"拍藥袋"}</div>
                    </div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Today Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "8px 10px"}}>
                    <PillIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#0F8B8D"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"今天要吃 3 種藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"1 拍藥袋"}</div>
              </div>
              <div data-name={"Key Screen 2"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone B2"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#F3F8F9", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div data-name={"Back Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                    <ChevronLeftIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#12303A"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"辨識結果"}</div>
                  </div>
                  <div data-name={"Pill Photo"} style={{alignSelf: "stretch", height: 78, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Capsule"} style={{width: 58, height: 24, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#0F8B8D"}} />
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#CFE9EA"}} />
                    </div>
                  </div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"脈優 5mg"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"降血壓・早餐後吃 1 顆"}</div>
                  <div data-name={"Confidence Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div data-name={"Confidence Pill"} style={{position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #0F8B8D", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 8px"}}>
                      <CheckIcon size={9} style={{width: 9, height: 9, position: "relative", flexShrink: 0, color: "#0F8B8D"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 700, whiteSpace: "pre"}}>{"有 92% 把握"}</div>
                    </div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Ask Pharmacist Button"} style={{alignSelf: "stretch", height: 38, position: "relative", flexShrink: 0, background: "#0F8B8D", borderRadius: 8, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"請藥師確認"}</div>
                  </div>
                  <div data-name={"Add Button"} style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"加入今日用藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"2 辨識結果"}</div>
              </div>
              <div data-name={"Key Screen 3"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone B3"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#F3F8F9", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"今日用藥"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"3 種・已經吃 1 種"}</div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#0F8B8D", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"早上"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"脈優"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"早餐後 1 顆"}</div>
                    </div>
                    <div data-name={"Done Mark"} style={{width: 16, height: 16, position: "relative", flexShrink: 0, background: "#0F8B8D", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={10} style={{width: 10, height: 10, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#0F8B8D", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"中午"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"庫魯化"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"午餐後 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #5C7780", borderRadius: "50%"}} />
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 8, boxShadow: "inset 0 0 0 1px #D3E3E6", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#0F8B8D", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"睡前"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"冠脂妥"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#5C7780", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"睡前 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #5C7780", borderRadius: "50%"}} />
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Call Pharmacist Button"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 8, boxShadow: "inset 0 0 0 1.5px #0F8B8D", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <PhoneIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#0F8B8D"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#12303A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"問林藥師"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"3 今日用藥"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Proposal C"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Proposal Info"} style={{width: 228, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "22px 20px 20px 24px"}}>
              <div data-name={"Proposal Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"提案 C"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"夜讀高對比"}</div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"黑底黃字、整塊大按鈕，眼睛不好也看得清楚。"}</div>
              <div data-name={"Palette"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#101114", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#FFD23F", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#FFFFFF", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
                <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#FFFFFF", boxShadow: "inset 0 0 0 1px var(--border-card)", borderRadius: "50%"}} />
              </div>
              <div data-name={"Specs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"內文字級"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"24 pt"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"文字對比"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"19 : 1"}</div>
                </div>
                <div data-name={"Spec Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"查到藥"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"2 步"}</div>
                </div>
              </div>
              <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"選這個 Button"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"選這個"}</div>
              </div>
            </div>
            <div data-name={"Key Screens"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", gap: 18, alignItems: "flex-start", justifyContent: "center", padding: "20px 16px 16px 16px"}}>
              <div data-name={"Key Screen 1"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone C1"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#101114", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"早安，陳阿姨"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 900, lineHeight: 1.25, whiteSpace: "pre-wrap"}}>{"拍藥袋，\n就知道怎麼吃"}</div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Camera Block"} style={{alignSelf: "stretch", height: 124, position: "relative", flexShrink: 0, background: "#FFD23F", borderRadius: 4, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <CameraIcon size={38} style={{width: 38, height: 38, position: "relative", flexShrink: 0, color: "#101114"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#101114", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 900, whiteSpace: "pre"}}>{"拍藥袋"}</div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Today Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#22242B", borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "8px 10px"}}>
                    <PillIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFD23F"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"今天要吃 3 種藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"1 拍藥袋"}</div>
              </div>
              <div data-name={"Key Screen 2"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone C2"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#101114", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div data-name={"Back Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                    <ChevronLeftIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"辨識結果"}</div>
                  </div>
                  <div data-name={"Pill Photo"} style={{alignSelf: "stretch", height: 78, position: "relative", flexShrink: 0, background: "#22242B", borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Capsule"} style={{width: 58, height: 24, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#FFD23F"}} />
                      <div style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#FFFFFF"}} />
                    </div>
                  </div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 900, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"脈優 5mg"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"降血壓・早餐後吃 1 顆"}</div>
                  <div data-name={"Confidence Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div data-name={"Confidence Pill"} style={{position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFD23F", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 8px"}}>
                      <CheckIcon size={9} style={{width: 9, height: 9, position: "relative", flexShrink: 0, color: "#FFD23F"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 700, whiteSpace: "pre"}}>{"有 92% 把握"}</div>
                    </div>
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Ask Pharmacist Button"} style={{alignSelf: "stretch", height: 38, position: "relative", flexShrink: 0, background: "#FFD23F", borderRadius: 4, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#101114", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"請藥師確認"}</div>
                  </div>
                  <div data-name={"Add Button"} style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"加入今日用藥"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"2 辨識結果"}</div>
              </div>
              <div data-name={"Key Screen 3"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "center"}}>
                <div data-name={"Phone C3"} style={{width: 156, height: 320, position: "relative", flexShrink: 0, background: "#101114", borderRadius: 24, boxShadow: "inset 0 0 0 3px #29262F", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "20px 13px 14px 13px", overflow: "hidden"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 900, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"今日用藥"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 9, fontWeight: 500, lineHeight: 1.3, whiteSpace: "pre-wrap"}}>{"3 種・已經吃 1 種"}</div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#22242B", borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFD23F", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"早上"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"脈優"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"早餐後 1 顆"}</div>
                    </div>
                    <div data-name={"Done Mark"} style={{width: 16, height: 16, position: "relative", flexShrink: 0, background: "#FFD23F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <CheckIcon size={10} style={{width: 10, height: 10, position: "relative", flexShrink: 0, color: "#101114"}} />
                    </div>
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#22242B", borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFD23F", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"中午"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"庫魯化"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"午餐後 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #B8BAC2", borderRadius: "50%"}} />
                  </div>
                  <div data-name={"Dose Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#22242B", borderRadius: 4, boxShadow: "inset 0 0 0 1px #3A3D47", display: "flex", flexDirection: "row", gap: 7, alignItems: "center", padding: "7px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFD23F", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 800, whiteSpace: "pre"}}>{"睡前"}</div>
                    <div data-name={"Dose Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 10, fontWeight: 700, whiteSpace: "pre"}}>{"冠脂妥"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#B8BAC2", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 8, fontWeight: 500, whiteSpace: "pre"}}>{"睡前 1 顆"}</div>
                    </div>
                    <div style={{width: 16, height: 16, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1.5px #B8BAC2", borderRadius: "50%"}} />
                  </div>
                  <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Call Pharmacist Button"} style={{alignSelf: "stretch", height: 36, position: "relative", flexShrink: 0, borderRadius: 4, boxShadow: "inset 0 0 0 1.5px #FFD23F", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <PhoneIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#FFD23F"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"問林藥師"}</div>
                  </div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"3 今日用藥"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"概念書定案了。我照 MVP 範圍畫了 3 個視覺提案，每個都是同樣 3 張關鍵畫面，方便你並排比。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"我建議 A：字最大、主流程只要 2 步，最貼近「字要大、步驟要少」。C 對眼睛不好的人最清楚，但整體比較硬。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"B 看起來比較專業？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"對，B 最像藥局的說明單，藥師那邊接受度會高；但內文只有 18 pt，長輩讀起來吃力。你決定："}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"用哪個視覺提案做原型？"}</div>
              </div>
              <div data-name={"Proposal Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--text-primary)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div data-name={"Radio"} style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--text-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: "50%"}} />
                </div>
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"A 暖陽大字"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"字最大・查到藥只要 2 步"}</div>
                </div>
              </div>
              <div data-name={"Proposal Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF99", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 1.5px var(--border-strong)", borderRadius: "50%"}} />
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"B 診所清爽"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"最像藥局說明單・內文偏小"}</div>
                </div>
              </div>
              <div data-name={"Proposal Option"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF99", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                <div style={{width: 20, height: 20, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 0 0 1.5px var(--border-strong)", borderRadius: "50%"}} />
                <div data-name={"Option Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"C 夜讀高對比"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"對比最高・風格比較硬"}</div>
                </div>
              </div>
              <div data-name={"Decision Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 4px 0px 4px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"選好後我會做成一個點得動的 HTML 檔，大約 9 個畫面。"}</div>
              </div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"調整"}</div>
                </div>
                <div data-name={"用 A 產出原型 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"產出原型"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"設計大師"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"3 個視覺提案畫好了"}</div>
                <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
