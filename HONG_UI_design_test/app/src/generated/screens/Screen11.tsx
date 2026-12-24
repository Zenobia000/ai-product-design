import { ArrowRight as ArrowRightIcon, BookOpenText as BookOpenTextIcon, Check as CheckIcon, ChevronDown as ChevronDownIcon, ChevronRight as ChevronRightIcon, OctagonAlert as OctagonAlertIcon, Share as ShareIcon, UserCheck as UserCheckIcon, X as XIcon } from 'lucide-react'
import Composer1 from '../shared/Composer1'
import ProjectNav2 from '../shared/ProjectNav2'
import SectionHead1 from '../shared/SectionHead1'
import TopBar1 from '../shared/TopBar1'

export default function Screen11() {
  return (
    <div data-name={"概念書與方向決策"} style={{width: 1440, height: 2980, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar1 />
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <ProjectNav2 />
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"產品方向"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"7 段骨架・每段標出證據來源與還沒驗證的地方"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF00", borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Report Entry"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: "24px 28px"}}>
            <div data-name={"Entry Top"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
              <div data-name={"Entry Icon"} style={{width: 56, height: 56, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 16, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <BookOpenTextIcon size={26} style={{width: 26, height: 26, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
              </div>
              <div data-name={"Entry Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"產品概念書"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"v1・7 段骨架・真人 5 位・社群 412 則"}</div>
              </div>
              <ChevronRightIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"拍藥袋，3 步知道這顆怎麼吃。"}</div>
            <div data-name={"Key Figures"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
              <div data-name={"Figure 覺得自己查藥很難"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"5"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"／6 項"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"5W1H 有真人或社群證據"}</div>
              </div>
              <div data-name={"Figure 說藥名太像、記不住"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"4"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"家競品"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"都要先打出完整藥名"}</div>
              </div>
              <div data-name={"Figure 最靠顏色和形狀認藥"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"80"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"% 以上"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"驗收門檻：3 步內查到吃法"}</div>
              </div>
            </div>
            <div data-name={"Entry Bottom"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div data-name={"Entry Tag"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"3 處還沒驗證"}</div>
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"開啟報告 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 18px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"開啟概念書"}</div>
                <ArrowRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
              </div>
            </div>
          </div>
          <div data-name={"Unverified Notice"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "12px 16px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"付費意願、用藥提醒、子女代付這 3 處還沒驗證，概念書裡都有標出來。"}</div>
          </div>
        </div>
      </div>
      <div style={{position: "absolute", left: 0, top: 0, width: 1440, height: 2980, background: "#18171C80"}} />
      <div data-name={"Report Modal"} style={{position: "absolute", left: 116, top: 48, width: 1208, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "0px 24px 64px 0px #18171C4D", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
        <div data-name={"Modal Header"} style={{alignSelf: "stretch", height: 68, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 16px 0px 24px"}}>
          <div data-name={"Modal Icon"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
            <BookOpenTextIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
          </div>
          <div data-name={"Modal Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"產品概念書"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"7 段骨架・真人 5 位・社群 412 則・3 處還沒驗證"}</div>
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
            <div data-name={"Section 1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <SectionHead1 />
              <div data-name={"One Liner"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 24, fontWeight: 800, lineHeight: 1.35, whiteSpace: "pre-wrap"}}>{"拍藥袋，3 步知道這顆怎麼吃"}</div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"自己管藥的長輩拿藥回家後，分不出哪顆是哪顆。不用打藥名，拍一下藥袋，就看到大字寫的吃法。"}</div>
              </div>
              <div data-name={"5W1H Grid"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start"}}>
                <div data-name={"5W1H Row"} style={{alignSelf: "stretch", height: 128, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"Who・誰"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"65 歲以上、自己管藥的長輩"}</div>
                    </div>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                    </div>
                  </div>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"When・何時"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"拿藥回家、要吃藥的那一刻"}</div>
                    </div>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 4 位"}</div>
                    </div>
                  </div>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"Where・在哪"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"家裡，身邊沒有子女或藥師"}</div>
                    </div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"社群 81 則"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"5W1H Row"} style={{alignSelf: "stretch", height: 128, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"What・卡在哪"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥名太像，分不出哪顆是哪顆"}</div>
                    </div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"社群 128 則"}</div>
                    </div>
                  </div>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"Why・為什麼"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥名是英文、吃法是縮寫，只能靠顏色認"}</div>
                    </div>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 3 位"}</div>
                    </div>
                  </div>
                  <div data-name={"5W1H Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"How・怎麼解"}</div>
                    <div data-name={"Cell Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"拍藥袋、自動辨識、大字白話吃法"}</div>
                    </div>
                    <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Section 2"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"目標受眾與使用情境"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"人物卡出自社群抱怨與訪談"}</div>
              </div>
              <div data-name={"Audience Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
                <div data-name={"Core Segment"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 16}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"核心族群"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"自己管藥的長輩"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"65 歲以上，一天吃 3 種藥以上，看不懂藥袋上的英文藥名和縮寫。"}</div>
                  <div data-name={"Segment Evidence"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                    </div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"社群 412 則"}</div>
                    </div>
                  </div>
                  <div data-name={"Secondary Segment"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "10px 0px 0px 0px"}}>
                    <div data-name={"Secondary Head"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"次要族群"}</div>
                      <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                      </div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"不住一起、幫爸媽拿藥的子女。"}</div>
                  </div>
                </div>
                <div data-name={"Persona Card"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Persona Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                    <div style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "url('/images/persona-aunt-68.png') center / cover no-repeat", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}} />
                    <div data-name={"Persona Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"68 歲・一天 5 種藥"}</div>
                    </div>
                  </div>
                  <div data-name={"Persona Field"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"使用情境"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"晚餐後在餐桌上分藥，白色的藥有三顆。"}</div>
                  </div>
                  <div data-name={"Persona Field"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"邊界情境"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥袋皺了、字被折到，或光線太暗。"}</div>
                  </div>
                  <div data-name={"Simulation Check"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "10px 12px"}}>
                    <div data-name={"Check Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 模擬測試假設"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"會自己拍藥袋"}</div>
                    <div data-name={"Check Result"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"AI 3／3・真人 4／5"}</div>
                      <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"相近"}</div>
                      </div>
                    </div>
                  </div>
                </div>
                <div data-name={"Persona Card"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Persona Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                    <div style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "url('/images/persona-daughter-34.png') center / cover no-repeat", borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center", overflow: "hidden"}} />
                    <div data-name={"Persona Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"代拿女兒"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"34 歲・幫爸爸拿藥"}</div>
                    </div>
                  </div>
                  <div data-name={"Persona Field"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"使用情境"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"週末回家，幫爸爸把一週的藥分好。"}</div>
                  </div>
                  <div data-name={"Persona Field"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"邊界情境"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"人不在身邊，只能用電話教爸爸操作。"}</div>
                  </div>
                  <div data-name={"Simulation Check"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: "10px 12px"}}>
                    <div data-name={"Check Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 模擬測試假設"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"需要子女代設"}</div>
                    <div data-name={"Check Result"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"AI 1／3・真人 3／5"}</div>
                      <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"不像・AI 低估"}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Section 3"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"價值主張與差異化"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"對照 4 個競品、1,240 則評價"}</div>
              </div>
              <div data-name={"Value Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
                <div data-name={"Value Proposition"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"價值主張"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"不用打藥名，拍一下藥袋就知道這顆怎麼吃。"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"核心體驗亮點"}</div>
                  <div data-name={"Highlight"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"找得到"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"拍藥袋，不用認英文藥名"}</div>
                  </div>
                  <div data-name={"Highlight"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看得懂"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"吃法寫成一句白話，字放大"}</div>
                  </div>
                  <div data-name={"Highlight"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"放得下心"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"辨識結果有藥師覆核"}</div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"待驗證"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Why Not Others"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"為什麼不是現有方案"}</div>
                  <div data-name={"Alternative"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "11px 0px"}}>
                    <div style={{width: 132, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"用藥小幫手、藥袋通"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"要打藥名，長輩打不出英文"}</div>
                  </div>
                  <div data-name={"Alternative"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "11px 0px"}}>
                    <div style={{width: 132, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"MedNote"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"靠掃條碼，藥袋上常常沒有"}</div>
                  </div>
                  <div data-name={"Alternative"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "11px 0px"}}>
                    <div style={{width: 132, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"藥局 LINE"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"要等藥師回，回覆慢"}</div>
                  </div>
                  <div data-name={"Alternative"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "11px 0px"}}>
                    <div style={{width: 132, position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre-wrap"}}>{"問子女"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"子女不在身邊，只能等週末"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Section 4"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"4"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"可行性三向檢核"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"綠＝有把握　橘＝有風險　灰＝還不知道"}</div>
              </div>
              <div data-name={"Feasibility Row"} style={{alignSelf: "stretch", height: 244, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
                <div data-name={"Feasibility Column"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Feasibility Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"市場"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"有風險"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--warning)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"願付意願"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"真人 5 位只有 1 位願意付，AI 高估了"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"取得成本"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"走社區藥局導入，成本還沒估"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--success)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"切入時機"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"4 個競品都還要打藥名"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Feasibility Column"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Feasibility Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"技術"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"大致可行"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--success)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"現有能力"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"印刷藥袋辨識得出來，皺褶和手寫待測"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--warning)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"資料／模型依賴"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"靠藥品資料庫和辨識模型，要定期更新"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--warning)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"維運風險"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"辨識錯了要能回報、立刻下架"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Feasibility Column"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Feasibility Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"策略／商業"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"待驗證"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--success)", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"公司定位"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"符合高齡健康主軸"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"營收或留存"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥局付費導入，長輩免費用"}</div>
                    </div>
                  </div>
                  <div data-name={"Feasibility Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Dot Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
                      <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#AEADB8", borderRadius: "50%"}} />
                    </div>
                    <div data-name={"Item Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"法規限制"}</div>
                      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"只轉述藥袋內容，不給用藥建議"}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Roadmap"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Roadmap Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"Roadmap"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"每一段過關才往下"}</div>
              </div>
              <div data-name={"Roadmap Phases"} style={{alignSelf: "stretch", height: 192, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
                <div data-name={"Roadmap Phase"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Phase Marker"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{width: 12, height: 12, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                    <div style={{flex: "1 1 0", minWidth: 0, height: 2, position: "relative", background: "#E28F4066", borderRadius: 1}} />
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"現在・第 1–4 週"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"MVP：拍得到、看得懂"}</div>
                  <div data-name={"Phase Items"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"拍藥袋找藥"}</div>
                    </div>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"大字白話吃法"}</div>
                    </div>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"劑量提醒"}</div>
                    </div>
                  </div>
                  <div data-name={"Phase Gate"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "8px 10px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"過關：5 位裡 4 位 3 步內查到吃法"}</div>
                  </div>
                </div>
                <div data-name={"Roadmap Phase"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Phase Marker"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{width: 12, height: 12, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
                    <div style={{flex: "1 1 0", minWidth: 0, height: 2, position: "relative", background: "#18171C1F", borderRadius: 1}} />
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"接著・第 5–8 週"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"放心用"}</div>
                  <div data-name={"Phase Items"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"藥師覆核辨識結果"}</div>
                    </div>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"子女遠端協助"}</div>
                    </div>
                  </div>
                  <div data-name={"Phase Gate"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "8px 10px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"過關：2 位藥師都說流程可行"}</div>
                  </div>
                </div>
                <div data-name={"Roadmap Phase"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                  <div data-name={"Phase Marker"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{width: 12, height: 12, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 2px #18171C4D", borderRadius: "50%"}} />
                    <div style={{flex: "1 1 0", minWidth: 0, height: 2, position: "relative", background: "#18171C1F", borderRadius: 1}} />
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"之後・第 9 週起"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"再擴大"}</div>
                  <div data-name={"Phase Items"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"語音操作"}</div>
                    </div>
                    <div data-name={"Phase Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: "50%"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"付費方案"}</div>
                    </div>
                  </div>
                  <div data-name={"Phase Gate"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "8px 10px"}}>
                    <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"過關：8 位裡 3 位願意付費"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Section 5"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"5"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"設計取捨與衝突清單"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"這版先保哪一邊，先寫明"}</div>
              </div>
              <div data-name={"Tradeoffs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "flex-start"}}>
                <div data-name={"Tradeoff"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 0px"}}>
                  <div data-name={"Kept Side"} style={{width: 140, height: 34, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"辨識準確"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"vs"}</div>
                  <div data-name={"Other Side"} style={{width: 128, height: 34, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"查得快"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"錯了比慢嚴重，信心不夠就不顯示"}</div>
                </div>
                <div data-name={"Tradeoff"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 0px"}}>
                  <div data-name={"Kept Side"} style={{width: 140, height: 34, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"字大、步驟少"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"vs"}</div>
                  <div data-name={"Other Side"} style={{width: 128, height: 34, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"資訊完整"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"一頁只講一件事，其他收進「更多」"}</div>
                </div>
                <div data-name={"Tradeoff"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 0px"}}>
                  <div data-name={"Kept Side"} style={{width: 140, height: 34, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"長輩自己用"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"vs"}</div>
                  <div data-name={"Other Side"} style={{width: 128, height: 34, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"子女代設彈性"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"代設放到後續，先確認長輩自己做得到"}</div>
                </div>
                <div data-name={"Tradeoff"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 0px"}}>
                  <div data-name={"Kept Side"} style={{width: 140, height: 34, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center"}}>
                    <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"免註冊上手"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"vs"}</div>
                  <div data-name={"Other Side"} style={{width: 128, height: 34, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"個人化提醒"}</div>
                  </div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"先不建帳號，提醒只存在這支手機"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Section 6"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"6"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"MVP 範圍與驗收指標"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"第 1–4 週"}</div>
              </div>
              <div data-name={"MVP Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
                <div data-name={"Scope Column"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 16}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"做什麼"}</div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"拍藥袋找藥"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"驗收：3 步內找到這顆藥"}</div>
                    </div>
                  </div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"大字白話吃法"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"驗收：不靠放大鏡念得出來"}</div>
                    </div>
                  </div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <CheckIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"劑量提醒"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"驗收：提醒後 10 分鐘內確認"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Scope Column"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: 16}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"明確不做"}</div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <XIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"子女遠端協助"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"先確認長輩自己做得到"}</div>
                    </div>
                  </div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <XIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"語音操作"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"放到第 9 週以後"}</div>
                    </div>
                  </div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <XIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"付費方案"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"願付意願還沒驗證"}</div>
                    </div>
                  </div>
                  <div data-name={"Scope Item"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                      <XIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    </div>
                    <div data-name={"Scope Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"用藥建議"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"法規不允許，只轉述藥袋"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Leading Metrics"} style={{width: 264, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"上線後看這 2 個領先指標"}</div>
                  <div data-name={"Metric Tile"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"3 步內查到吃法的比例"}</div>
                    <div data-name={"Metric Value"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 24, fontWeight: 800, whiteSpace: "pre"}}>{"≥ 80%"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                      </div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"試用 5 位裡 4 位做到"}</div>
                  </div>
                  <div data-name={"Metric Tile"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"7 天內回來再查一次"}</div>
                    <div data-name={"Metric Value"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 24, fontWeight: 800, whiteSpace: "pre"}}>{"≥ 40%"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                      </div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"上線後才量得到"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Section 7"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: "22px 24px"}}>
              <div data-name={"Section Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div data-name={"Section Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"7"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"人機協作與風險控管"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"3 個節點一定要真人點頭"}</div>
              </div>
              <div data-name={"Risk Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
                <div data-name={"Human Checkpoints"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"人工審核節點"}</div>
                  <div data-name={"Checkpoint Flow"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div data-name={"AI Step"} style={{width: 132, position: "relative", flexShrink: 0, borderRadius: 10, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"AI 辨識藥袋"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Human Step"} style={{width: 112, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 10, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center", padding: "7px 10px"}}>
                      <UserCheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"藥師覆核"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Outcome Step"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"顯示吃法"}</div>
                    </div>
                  </div>
                  <div data-name={"Checkpoint Flow"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div data-name={"AI Step"} style={{width: 132, position: "relative", flexShrink: 0, borderRadius: 10, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"AI 寫白話吃法"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Human Step"} style={{width: 112, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 10, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center", padding: "7px 10px"}}>
                      <UserCheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"藥師審稿"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Outcome Step"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"上線"}</div>
                    </div>
                  </div>
                  <div data-name={"Checkpoint Flow"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div data-name={"AI Step"} style={{width: 132, position: "relative", flexShrink: 0, borderRadius: 10, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"AI 整理研究結論"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Human Step"} style={{width: 112, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 10, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", justifyContent: "center", padding: "7px 10px"}}>
                      <UserCheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"PM 採納"}</div>
                    </div>
                    <ArrowRightIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                    <div data-name={"Outcome Step"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "7px 10px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"進設計"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Exit And Handoff"} style={{width: 300, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
                  <div data-name={"Exit Rules"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"失敗退場機制"}</div>
                    <div data-name={"Exit Rule"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                      <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                        <OctagonAlertIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--warning)"}} />
                      </div>
                      <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"辨識信心不夠：不顯示吃法，請使用者問藥師"}</div>
                    </div>
                    <div data-name={"Exit Rule"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                      <div data-name={"Icon Slot"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 0px 0px 0px"}}>
                        <OctagonAlertIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--warning)"}} />
                      </div>
                      <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"連續 2 輪沒過關：停下來，回到找方向"}</div>
                    </div>
                  </div>
                  <div data-name={"Handoff Spec"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"匯出／交接規格"}</div>
                    <div data-name={"Handoff Files"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "flex-start"}}>
                      <div data-name={"Handoff Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"概念書 PDF"}</div>
                      </div>
                      <div data-name={"Handoff Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"需求 Markdown"}</div>
                      </div>
                      <div data-name={"Handoff Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"證據連結 CSV"}</div>
                      </div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"交給設計大師：方向、MVP 範圍、取捨清單。"}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"概念書照 7 段骨架寫好了。還沒驗證的地方我都標出來，沒有寫成結論。"}</div>
              <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
                <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"AI 人設說的可以信嗎？"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"3 題裡只有 1 題跟真人相近。付費意願 AI 高估了，這題以真人為準。"}</div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"所以商業假設我標成還沒驗證，沒有寫進依據。"}</div>
              <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                  <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
                </div>
                <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"要用這個方案開始設計產品嗎？"}</div>
                </div>
                <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                  <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                  </div>
                  <div data-name={"開始設計 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"開始設計介面"}</div>
                  </div>
                </div>
              </div>
            </div>
            <Composer1 />
          </div>
        </div>
      </div>
    </div>
  )
}
