import { ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, ChevronRight as ChevronRightIcon, MousePointerClick as MousePointerClickIcon, Smartphone as SmartphoneIcon, X as XIcon } from 'lucide-react'
import Composer2 from '../shared/Composer2'
import IssueList1 from '../shared/IssueList1'
import Phone1 from '../shared/Phone1'
import ProjectNav3 from '../shared/ProjectNav3'
import ReplayProgress1 from '../shared/ReplayProgress1'
import TestPlan1 from '../shared/TestPlan1'
import ThumbFrame1 from '../shared/ThumbFrame1'
import ThumbFrame2 from '../shared/ThumbFrame2'
import TopBar3 from '../shared/TopBar3'

export default function Screen20() {
  return (
    <div data-name={"AI 內測"} style={{width: 1440, height: 1290, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar3 />
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <ProjectNav3 />
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div data-name={"Title Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"AI 內測"}</div>
                <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 觀察・待真人確認"}</div>
                </div>
              </div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"基準版本 v1.0・從 0→1 核可的方向帶入・"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"看那次決策"}</div>
              </div>
            </div>
            <div data-name={"在新分頁打開 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"在新分頁打開"}</div>
            </div>
          </div>
          <div data-name={"Task Header"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Task Info"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "14px 18px"}}>
              <div data-name={"Task Icon"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <SmartphoneIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
              </div>
              <div data-name={"Task Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"原型任務"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"查到一顆藥怎麼吃・原型 v1.0・6 位 AI 受測者"}</div>
              </div>
            </div>
            <div data-name={"Result Tabs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start", padding: "0px 18px"}}>
              <div data-name={"Result Tab"} style={{height: 42, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"洞察"}</div>
              </div>
              <div data-name={"Result Tab"} style={{height: 42, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"逐字稿"}</div>
              </div>
              <div data-name={"Result Tab"} style={{height: 42, position: "relative", flexShrink: 0, boxShadow: "inset 0 -2px 0 0 var(--text-primary)", display: "flex", flexDirection: "row", alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"分析"}</div>
              </div>
              <div data-name={"Result Tab"} style={{height: 42, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"旅程"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Test Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
            <div data-name={"Test Main"} style={{width: 404, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start"}}>
              <div data-name={"Click Map"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "18px 20px 26px 20px"}}>
                <div data-name={"Heat Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"第 1 頁 選藥"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"View Select"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                    <MousePointerClickIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"點擊圖"}</div>
                    <ChevronDownIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                </div>
                <div data-name={"Click Stats"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"6 位受測者・18 次點擊・沒有人點到最下面的劑量提醒"}</div>
                </div>
                <div data-name={"Heat Stage"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#3A3940", borderRadius: 16, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center", padding: "20px 0px"}}>
                  <Phone1 />
                  <div data-name={"Click Layer"} style={{position: "absolute", left: 50, top: 20, width: 264, height: 524, background: "#18171C73", borderRadius: 36, overflow: "hidden"}}>
                    <XIcon size={18} style={{position: "absolute", left: 51, top: 125, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 111, top: 121, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 161, top: 129, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 196, top: 123, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 219, top: 127, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 31, top: 175, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 87, top: 177, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 109, top: 171, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 141, top: 177, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 61, top: 231, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 141, top: 227, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 217, top: 233, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 81, top: 299, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 219, top: 297, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 131, top: 367, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 123, top: 61, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 21, top: 431, width: 18, height: 18, color: "#FFFFFF"}} />
                    <XIcon size={18} style={{position: "absolute", left: 191, top: 421, width: 18, height: 18, color: "#FFFFFF"}} />
                  </div>
                </div>
                <div data-name={"Page Thumbs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", justifyContent: "center"}}>
                  <ChevronLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <ThumbFrame1 />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"選藥"}</div>
                  </div>
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <ThumbFrame2 />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"劑量"}</div>
                  </div>
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <div data-name={"Thumb Frame"} style={{width: 52, height: 84, position: "relative", flexShrink: 0, opacity: 0.6, background: "var(--bg-muted)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "8px 6px"}}>
                      <div style={{width: 26, height: 8, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 14, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 14, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 14, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"提醒・沒走到"}</div>
                  </div>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
              </div>
              <div data-name={"Route Replay"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "18px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"旅程重播・獨居阿姨"}</div>
                <ReplayProgress1 />
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"放聲思考：「藥名我不會打…這個放大鏡是要打字嗎？」"}</div>
              </div>
            </div>
            <div data-name={"Test Side"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start"}}>
              <IssueList1 />
              <TestPlan1 />
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"原型做好了，3 頁都能點。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"6 位 AI 受測者照測試任務各走了一遍，找到 3 處可能卡住，其中 2 處信心高。這是 AI 觀察，不是真人結果。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"信心低的那個也要測嗎？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"會排進真人觀察表給研究員留意，但不會直接寫進報告。你決定："}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"要把原型拿去給真實使用者測試嗎？"}</div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"AI 內測找到 3 處可能卡住，還沒有任何真人走過這版原型。"}</div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                </div>
                <div data-name={"拿去測 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"拿去測"}</div>
                </div>
              </div>
            </div>
          </div>
          <Composer2 />
        </div>
      </div>
    </div>
  )
}
