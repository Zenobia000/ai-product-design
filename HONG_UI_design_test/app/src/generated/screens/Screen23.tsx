import { ArrowLeft as ArrowLeftIcon, AudioLines as AudioLinesIcon, Check as CheckIcon, ChevronUp as ChevronUpIcon, CornerDownRight as CornerDownRightIcon, Eye as EyeIcon, ListChecks as ListChecksIcon, Mic as MicIcon, PhoneOff as PhoneOffIcon, Plus as PlusIcon, ShieldCheck as ShieldCheckIcon, Smartphone as SmartphoneIcon, TriangleAlert as TriangleAlertIcon, Video as VideoIcon } from 'lucide-react'
import TopBar4 from '../shared/TopBar4'

export default function Screen23() {
  return (
    <div data-name={"真人主訪與 AI 副手"} style={{width: 1440, height: 1400, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar4 />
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1→100・第 3 場訪談中"}</div>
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
          <div data-name={"Nav 開發原型"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"開發原型"}</div>
          </div>
          <div data-name={"Nav 測試驗證"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"測試驗證"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"第 3 場訪談"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"受訪者 3・任務「查到一顆藥怎麼吃」・原型 v1.0"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Interview Stage"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Question Progress"} style={{alignSelf: "stretch", height: 4, position: "relative", flexShrink: 0, background: "var(--bg-muted)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div style={{width: 288, height: 4, position: "relative", flexShrink: 0, background: "var(--evidence-human)"}} />
            </div>
            <div data-name={"Canvas Wrap"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 10px 0px 10px"}}>
              <div data-name={"Stage Canvas"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start", padding: "20px 20px 24px 20px"}}>
                <div data-name={"Interview Outline"} style={{width: 348, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "16px 14px"}}>
                  <div data-name={"Outline Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 4px"}}>
                    <ListChecksIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"訪綱"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"已問 2／8 題"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"AI Listening Tag"} style={{height: 22, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "0px 8px"}}>
                      <AudioLinesIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"AI 跟著聽"}</div>
                    </div>
                  </div>
                  <div data-name={"Outline Section A"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 4px 2px 4px"}}>
                      <div data-name={"Section Badge"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"A"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"開場暖身"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"問完了"}</div>
                    </div>
                    <div data-name={"Outline Question A1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"A1"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"平常一天要吃幾種藥？"}</div>
                      </div>
                      <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                    <div data-name={"Outline Question A2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"A2"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥都放在家裡哪裡？"}</div>
                      </div>
                      <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                  </div>
                  <div data-name={"Outline Section B"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 4px 2px 4px"}}>
                      <div data-name={"Section Badge"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"B"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"查藥任務"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"正在問"}</div>
                    </div>
                    <div data-name={"Outline Question B1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 10, boxShadow: "inset 3px 0 0 0 var(--action-primary)", display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"B1"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"這顆白色的藥怎麼吃，你會怎麼做？"}</div>
                        <div data-name={"Off Topic Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                          <TriangleAlertIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--warning)"}} />
                          <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"已離題・這題還沒答完"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Outline Question B2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"B2"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"看到這個畫面，你第一眼看哪裡？"}</div>
                      </div>
                    </div>
                  </div>
                  <div data-name={"Outline Section C"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 4px 2px 4px"}}>
                      <div data-name={"Section Badge"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"C"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"看懂說明"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"還沒問"}</div>
                    </div>
                    <div data-name={"Outline Question C1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"C1"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"這段吃法，你會怎麼講給家人聽？"}</div>
                      </div>
                    </div>
                    <div data-name={"Outline Question C2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"C2"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"畫面上哪個字看不懂？"}</div>
                      </div>
                    </div>
                  </div>
                  <div data-name={"Outline Section D"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 4px 2px 4px"}}>
                      <div data-name={"Section Badge"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"D"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"家人協助"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"她先講到了"}</div>
                    </div>
                    <div data-name={"Outline Question D1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"D1"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"平常誰幫你分藥？"}</div>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「平常都是我女兒幫我分。」14:21"}</div>
                        <div data-name={"Answered Tag"} style={{position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                          <CornerDownRightIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                          <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"已回答到這題"}</div>
                        </div>
                      </div>
                    </div>
                    <div data-name={"Outline Question D2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start", padding: "8px 10px"}}>
                      <div style={{width: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"D2"}</div>
                      <div data-name={"Question Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 5, alignItems: "flex-start"}}>
                        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"如果拍照就能查，你會自己用嗎？"}</div>
                      </div>
                    </div>
                  </div>
                </div>
                <div data-name={"Stage Main"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 16, alignItems: "center", padding: "6px 0px 0px 0px"}}>
                  <div data-name={"Stage Tiles"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "flex-end"}}>
                    <div data-name={"Participant Video"} style={{width: 440, height: 280, position: "relative", flexShrink: 0, background: "url('/images/participant-video.png') center / cover no-repeat", borderRadius: 16, boxShadow: "0px 8px 24px 0px #18171C29", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
                      <div data-name={"Video Label"} style={{position: "absolute", left: 4, top: 253, background: "#00000080", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "4px 12px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"受訪者 3"}</div>
                      </div>
                      <div data-name={"Audio Badge"} style={{position: "absolute", left: 12, top: 12, width: 28, height: 28, background: "#00000099", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <AudioLinesIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      </div>
                    </div>
                    <div data-name={"Shared Screen"} style={{width: 156, height: 280, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 18, boxShadow: "0px 8px 24px 0px #18171C1F, inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "column", gap: 7, alignItems: "flex-start", padding: "12px 10px 10px 10px", overflow: "hidden"}}>
                      <div data-name={"Screen Label"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "3px 8px"}}>
                        <SmartphoneIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"她的螢幕"}</div>
                      </div>
                      <div style={{width: 64, height: 9, position: "relative", flexShrink: 0, background: "#E3E2E8", borderRadius: 4}} />
                      <div style={{alignSelf: "stretch", height: 20, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 6}} />
                      <div style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#E3E2E8", borderRadius: 6}} />
                      <div style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#E3E2E8", borderRadius: 6}} />
                      <div style={{alignSelf: "stretch", height: 30, position: "relative", flexShrink: 0, background: "#E3E2E8", borderRadius: 6}} />
                      <div style={{alignSelf: "stretch", height: 1, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{alignSelf: "stretch", height: 24, position: "relative", flexShrink: 0, background: "#DFF0EC", borderRadius: 6, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)"}} />
                    </div>
                  </div>
                  <div data-name={"Question Pill"} style={{height: 26, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"B1・第 3／8 題"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"這題還剩 4 分鐘"}</div>
                  </div>
                  <div data-name={"AI Copilot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#00000000", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Off Topic Alert"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 14, boxShadow: "inset 0 0 0 1px #8A5A0066", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "14px 16px"}}>
                      <div data-name={"Alert Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                        <TriangleAlertIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--warning)"}} />
                        <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"AI 判斷：已離題"}</div>
                        <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      </div>
                    </div>
                    <div data-name={"Option Cards"} style={{alignSelf: "stretch", height: 224, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                      <div data-name={"方案 1 順著問 D1 Card"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-selected)", borderRadius: 14, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 14}}>
                        <div data-name={"Option Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div data-name={"Option Badge"} style={{position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "2px 8px"}}>
                            <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"方案 1"}</div>
                          </div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"順著問 D1"}</div>
                        </div>
                        <div data-name={"Option Steps"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                          <div data-name={"Step 1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"1"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"接住她的話"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「女兒都怎麼幫你分？一次分一個禮拜嗎？」"}</div>
                            </div>
                          </div>
                          <div data-name={"Step 2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"2"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"追一句，把 D1 問完整"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「分好之後，你自己還會再對一次藥袋嗎？」"}</div>
                            </div>
                          </div>
                          <div data-name={"Step 3"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"3"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"用同一個話題繞回 B1"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「那女兒不在的時候，這顆白色的藥你會怎麼查？」"}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                      <div data-name={"方案 2 拉回 B1 Card"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 14, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 14}}>
                        <div data-name={"Option Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                          <div data-name={"Option Badge"} style={{position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "2px 8px"}}>
                            <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"方案 2"}</div>
                          </div>
                          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"拉回 B1"}</div>
                        </div>
                        <div data-name={"Option Steps"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                          <div data-name={"Step 1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"1"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"先肯定，不要打斷"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「有女兒幫忙真好，這段我記下來了。」"}</div>
                            </div>
                          </div>
                          <div data-name={"Step 2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"2"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"點名回到任務"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「我們先回到這顆白色的藥，你現在會怎麼查它怎麼吃？」"}</div>
                            </div>
                          </div>
                          <div data-name={"Step 3"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                            <div data-name={"Step Number"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"3"}</div>
                            </div>
                            <div data-name={"Step Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"還是講不出來，就請她做"}</div>
                              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"「不用講，直接在手機上做給我看就好。」"}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Control Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 18px"}}>
              <div data-name={"Bar Left"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"第 3 場・受訪者 3"}</div>
              </div>
              <div data-name={"Call Controls"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div data-name={"Device Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", overflow: "hidden"}}>
                  <div data-name={"Device Toggle"} style={{width: 38, height: 36, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <MicIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  </div>
                  <div style={{width: 1, height: 16, position: "relative", flexShrink: 0, background: "var(--border-card)"}} />
                  <div data-name={"Device Menu"} style={{width: 28, height: 36, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <ChevronUpIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                </div>
                <div data-name={"Device Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", overflow: "hidden"}}>
                  <div data-name={"Device Toggle"} style={{width: 38, height: 36, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <VideoIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  </div>
                  <div style={{width: 1, height: 16, position: "relative", flexShrink: 0, background: "var(--border-card)"}} />
                  <div data-name={"Device Menu"} style={{width: 28, height: 36, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <ChevronUpIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                </div>
                <div data-name={"結束訪談 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--error)", borderRadius: 10, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 14px"}}>
                  <PhoneOffIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"結束訪談"}</div>
                </div>
              </div>
              <div data-name={"Bar Right"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end"}}>
                <div style={{width: 7, height: 7, position: "relative", flexShrink: 0, background: "#E5484D", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"錄影中 14:15"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Interview Tabs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Interview Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-surface)", boxShadow: "inset 0 2px 0 0 var(--text-primary)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"逐字稿"}</div>
            </div>
            <div data-name={"Interview Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"重點摘要"}</div>
            </div>
            <div data-name={"Interview Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"觀察表 2／4"}</div>
            </div>
            <div data-name={"Interview Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"旁聽 2 人"}</div>
              <div data-name={"New Message Badge"} style={{height: 20, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"2 則新訊息"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Live Transcript"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "18px 20px"}}>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "2px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"13:48"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"你"}</div>
              <div data-name={"Line Text"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div data-name={"Masked Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"[姓名]"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"，現在想知道這顆白色的怎麼吃，你會怎麼做？"}</div>
              </div>
            </div>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "2px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"13:55"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"受訪"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"我先找…是這個放大鏡嗎？名字我不會打。"}</div>
            </div>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFF9E8", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "8px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"14:02"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"受訪"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"這邊寫早餐後，是指這顆嗎？"}</div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"停頓 8 秒"}</div>
              </div>
            </div>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "2px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"14:15"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"你"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"你剛剛停了一下。"}</div>
            </div>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFF9E8", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "8px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"14:21"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"受訪"}</div>
              <div data-name={"Line Text"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"平常都是我女兒"}</div>
                <div data-name={"Masked Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"[姓名]"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"幫我分，她在"}</div>
                <div data-name={"Masked Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"[地點]"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"上班。"}</div>
              </div>
              <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"已離題・答到 D1"}</div>
              </div>
            </div>
            <div data-name={"Transcript Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start", padding: "2px 10px"}}>
              <div style={{width: 40, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.8, whiteSpace: "pre-wrap"}}>{"14:30"}</div>
              <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.65, whiteSpace: "pre-wrap"}}>{"受訪"}</div>
              <div data-name={"Line Text"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"藥是"}</div>
                <div data-name={"Masked Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"[姓名]"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"林醫師開的，他的電話"}</div>
                <div data-name={"Masked Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"[電話]"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre"}}>{"你可以問。"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", height: 1, position: "relative", flexShrink: 0, background: "var(--border-card)"}} />
            <div data-name={"Masking Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "4px 10px 0px 10px"}}>
              <ShieldCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--success)"}} />
              <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"姓名、地點、電話在轉成文字時就遮掉。旁聽的甲方只看得到遮蔽後的版本，原文留在地端。"}</div>
              <div data-name={"Reveal Link"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <EyeIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"看原文"}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
