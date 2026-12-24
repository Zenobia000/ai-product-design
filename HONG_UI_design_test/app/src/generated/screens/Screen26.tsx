import { ArrowLeft as ArrowLeftIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, CornerDownLeft as CornerDownLeftIcon, Flame as FlameIcon, MessageSquare as MessageSquareIcon, Mic as MicIcon, MousePointerClick as MousePointerClickIcon, Play as PlayIcon, Plus as PlusIcon, Share as ShareIcon, User as UserIcon } from 'lucide-react'
import Phone1 from '../shared/Phone1'
import ThumbFrame1 from '../shared/ThumbFrame1'
import ThumbFrame2 from '../shared/ThumbFrame2'
import TopBar4 from '../shared/TopBar4'

export default function Screen26() {
  return (
    <div data-name={"初測報告"} style={{width: 1440, height: 1788, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1→100・初測完成・等你決定"}</div>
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
          <div data-name={"Nav 測試驗證"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"測試報告"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"5 位真人・任務「查到一顆藥怎麼吃」・原型 v1.0"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF00", borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Verdict"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 40, alignItems: "center", padding: "22px 24px"}}>
            <div data-name={"Verdict Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
              <div data-name={"Verdict Tags"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"未達標"}</div>
                </div>
                <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 700, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"5 位裡只有 1 位完成。多數人卡在「選藥」。"}</div>
              <div data-name={"Threshold Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"門檻是完成率 60%・研究員在 12/10 測試前定的・"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看計畫"}</div>
              </div>
            </div>
            <div data-name={"Compare Bars"} style={{width: 300, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start"}}>
              <div data-name={"Bar Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre-wrap"}}>{"完成"}</div>
                <div data-name={"Track"} style={{width: 200, height: 10, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                  <div style={{width: 40, height: 10, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"1／5"}</div>
              </div>
              <div data-name={"Bar Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{width: 32, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"門檻"}</div>
                <div data-name={"Track"} style={{width: 200, height: 10, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                  <div style={{width: 120, height: 10, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: 999}} />
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"3／5"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Report Tabs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
            <div data-name={"Report Tab"} style={{height: 40, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"洞察"}</div>
            </div>
            <div data-name={"Report Tab"} style={{height: 40, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"場次"}</div>
            </div>
            <div data-name={"Report Tab"} style={{height: 40, position: "relative", flexShrink: 0, boxShadow: "inset 0 -2px 0 0 var(--text-primary)", display: "flex", flexDirection: "row", alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"分析"}</div>
            </div>
            <div data-name={"Report Tab"} style={{height: 40, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"旅程"}</div>
            </div>
          </div>
          <div data-name={"Analytics"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Analytics Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"第 1 頁 選藥"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"5 位真人・61 次點擊"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Map Toggle"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 2, alignItems: "flex-start", padding: 3}}>
                <div data-name={"Heatmap Tab"} style={{height: 28, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "0px 1px 4px 0px #18171C14", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                  <FlameIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"熱點圖"}</div>
                </div>
                <div data-name={"Clickmap Tab"} style={{height: 28, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                  <MousePointerClickIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"點擊圖"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Analytics Body"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
              <div data-name={"Heat Stage"} style={{width: 300, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 12, alignItems: "center", padding: "18px 18px 14px 18px"}}>
                <Phone1 />
                <div data-name={"Heat Layer"} style={{position: "absolute", left: 18, top: 18, width: 264, height: 524, borderRadius: 36, overflow: "hidden"}}>
                  <div style={{position: "absolute", left: 45, top: 78, width: 210, height: 120, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #E5484DE0 0%, #FFB224C0 40.0%, #46A75870 72.0%, #46A75800 100%)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 25, top: 151, width: 90, height: 70, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #FFB224B0 0%, #46A75870 55.0%, #46A75800 100%)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 58, top: 202, width: 120, height: 84, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #E5484DE0 0%, #FFB224C0 40.0%, #46A75870 72.0%, #46A75800 100%)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 165, top: 282, width: 70, height: 60, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #FFB224B0 0%, #46A75870 55.0%, #46A75800 100%)", borderRadius: "50%"}} />
                  <div style={{position: "absolute", left: 100, top: 466, width: 60, height: 44, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #FFB224B0 0%, #46A75870 55.0%, #46A75800 100%)", borderRadius: "50%"}} />
                  <div data-name={"Heat Number"} style={{position: "absolute", left: 222, top: 104, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                  </div>
                  <div data-name={"Heat Number"} style={{position: "absolute", left: 176, top: 224, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                  </div>
                  <div data-name={"Heat Number"} style={{position: "absolute", left: 222, top: 470, width: 22, height: 22, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                  </div>
                </div>
                <div data-name={"Heat Legend"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"點得少"}</div>
                  <div style={{width: 90, height: 6, position: "relative", flexShrink: 0, background: "linear-gradient(90deg, #46A758 0%, #FFB224 50.0%, #E5484D 100%)", borderRadius: 999}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"點得多"}</div>
                </div>
              </div>
              <div data-name={"Heat Findings"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                <div data-name={"Findings Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 8px 0px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"發現（依卡住的人數排）"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"每條都連到片段"}</div>
                </div>
                <div data-name={"Heat Finding"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "14px 0px"}}>
                  <div data-name={"Finding Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                    <div data-name={"Finding Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"找不到「選藥」入口"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"4／5"}</div>
                  </div>
                  <div data-name={"Finding Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 32px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"都在搜尋框附近亂點，沒往下看藥品清單。"}</div>
                  </div>
                  <div data-name={"Finding Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"4 位"}</div>
                    </div>
                    <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 內測也列了"}</div>
                    </div>
                  </div>
                  <div data-name={"Finding Links"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Clip Pill"} style={{height: 26, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 10px"}}>
                      <PlayIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"03:12"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                  </div>
                </div>
                <div data-name={"Heat Finding"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "14px 0px"}}>
                  <div data-name={"Finding Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                    <div data-name={"Finding Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"劑量提醒容易漏看"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"3／5"}</div>
                  </div>
                  <div data-name={"Finding Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 32px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"最下面那一條幾乎沒人點，也沒人停下來看。"}</div>
                  </div>
                  <div data-name={"Finding Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"3 位"}</div>
                    </div>
                    <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 內測也列了"}</div>
                    </div>
                  </div>
                  <div data-name={"Finding Links"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Clip Pill"} style={{height: 26, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 10px"}}>
                      <PlayIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"14:02"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                  </div>
                </div>
                <div data-name={"Heat Finding"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: "14px 0px"}}>
                  <div data-name={"Finding Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                    <div data-name={"Finding Number"} style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#29262F", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"看不懂劑量單位"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"3／5"}</div>
                  </div>
                  <div data-name={"Finding Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 32px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"點了「5 mg」好幾次，以為可以點開說明。"}</div>
                  </div>
                  <div data-name={"Finding Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"3 位"}</div>
                    </div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 內測沒抓到"}</div>
                    </div>
                  </div>
                  <div data-name={"Finding Links"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 0px 0px 32px"}}>
                    <div data-name={"Clip Pill"} style={{height: 26, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 10px"}}>
                      <PlayIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"07:26"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Page Thumbs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", justifyContent: "center"}}>
              <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                <ThumbFrame1 />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"選藥・5 位都到"}</div>
              </div>
              <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                <ThumbFrame2 />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"劑量・4 位到"}</div>
              </div>
              <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                <ThumbFrame2 />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"提醒・1 位到"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Sessions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Sessions Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"場次回看"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"5 場・只有第 1 場完成任務"}</div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Session Pill"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 1 場"}</div>
              </div>
              <div data-name={"Session Pill"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 2 場"}</div>
              </div>
              <div data-name={"Session Pill"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 3 場"}</div>
              </div>
              <div data-name={"Session Pill"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 4 場"}</div>
              </div>
              <div data-name={"Session Pill"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 5 場"}</div>
              </div>
            </div>
            <div data-name={"Session Body"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
              <div data-name={"Session Face Video"} style={{width: 232, height: 300, position: "relative", flexShrink: 0, background: "url('/images/participant-video.png') center / cover no-repeat", borderRadius: 16, display: "flex", flexDirection: "column", alignItems: "flex-start", justifyContent: "flex-end", overflow: "hidden"}}>
                <div style={{position: "absolute", left: 0, top: 0, width: 232, height: 300, backdropFilter: "blur(7px)", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Video Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "linear-gradient(180deg, #00000000 0%, #000000B3 100%)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "20px 12px 10px 12px"}}>
                  <PlayIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                  <div data-name={"Video Track"} style={{flex: "1 1 0", minWidth: 0, height: 4, position: "relative", background: "#FFFFFF55", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div style={{width: 84, height: 4, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 999}} />
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"14:02 / 21:30"}</div>
                </div>
                <div data-name={"Video Label"} style={{position: "absolute", left: 10, top: 10, background: "#00000080", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 10px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"受訪者 3・臉部已模糊"}</div>
                </div>
              </div>
              <div data-name={"Session Transcript"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                <div data-name={"Transcript Tabs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
                  <div data-name={"Transcript Tab"} style={{height: 34, position: "relative", flexShrink: 0, boxShadow: "inset 0 -2px 0 0 var(--text-primary)", display: "flex", flexDirection: "row", alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"逐字稿"}</div>
                  </div>
                  <div data-name={"Transcript Tab"} style={{height: 34, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"筆記"}</div>
                  </div>
                </div>
                <div data-name={"Question Marker"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "4px 0px 0px 0px"}}>
                  <div data-name={"Question Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 8, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "3px 9px"}}>
                    <MessageSquareIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"題目 4"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <PlayIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"13:48"}</div>
                </div>
                <div data-name={"Speaker Turn"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Speaker Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <MicIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  </div>
                  <div data-name={"Turn Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div data-name={"Turn Name"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"主持人"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.55, whiteSpace: "pre-wrap"}}>{"現在想知道這顆白色的怎麼吃，你會怎麼做？"}</div>
                  </div>
                </div>
                <div data-name={"Speaker Turn"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Speaker Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <UserIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                  <div data-name={"Turn Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div data-name={"Turn Name"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"受訪者 3"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.55, whiteSpace: "pre-wrap"}}>{"我先找…是這個放大鏡嗎？名字我不會打。"}</div>
                  </div>
                </div>
                <div data-name={"Speaker Turn"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Speaker Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <UserIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                  <div data-name={"Turn Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div data-name={"Turn Name"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"受訪者 3"}</div>
                      <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"停頓 8 秒"}</div>
                      </div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.55, whiteSpace: "pre-wrap"}}>{"這邊寫早餐後，是指這顆嗎？"}</div>
                  </div>
                </div>
                <div data-name={"Question Marker"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "4px 0px 0px 0px"}}>
                  <div data-name={"Question Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 8, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "3px 9px"}}>
                    <MessageSquareIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"追問"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <PlayIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"14:15"}</div>
                </div>
                <div data-name={"Speaker Turn"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Speaker Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <MicIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  </div>
                  <div data-name={"Turn Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div data-name={"Turn Name"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"主持人"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.55, whiteSpace: "pre-wrap"}}>{"剛剛停下來的時候，在想什麼？"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", height: 1, position: "relative", flexShrink: 0, background: "var(--border-card)"}} />
            <div data-name={"Key Moments Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"關鍵時刻"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"點一下跳到那一段"}</div>
            </div>
            <div data-name={"Moment Cards"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
              <div data-name={"Moment Card"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"停頓 8 秒"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"受訪者 3 看到「早餐後」時"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 3 場 14:02"}</div>
              </div>
              <div data-name={"Moment Card"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"說做落差"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"說「很簡單」，實際求助 3 次"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 2 場 06:40"}</div>
              </div>
              <div data-name={"Moment Card"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"中途放棄"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"受訪者 5 在選藥頁關掉"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 5 場 03:55"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"初測 5 場整理好了。沒達標，5 位裡只有 1 位完成。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"AI 內測準嗎？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"它列的 2 項，真人都碰到了。有 1 項它沒抓到，我標在報告裡。"}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"要進入改版嗎？"}</div>
              </div>
              <div data-name={"Decision Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"初測沒達標，3 個問題各有 3 位以上卡住。65 歲以上只測到 1 位真人。"}</div>
              </div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                </div>
                <div data-name={"進入改版 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"進入改版"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"初測報告已交叉檢查"}</div>
                <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
