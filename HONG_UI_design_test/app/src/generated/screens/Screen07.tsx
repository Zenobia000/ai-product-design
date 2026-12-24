import { ArrowLeft as ArrowLeftIcon, ArrowRight as ArrowRightIcon, Check as CheckIcon, ChevronDown as ChevronDownIcon, CornerDownLeft as CornerDownLeftIcon, Mic as MicIcon, Minus as MinusIcon, Pencil as PencilIcon, Plus as PlusIcon, Share as ShareIcon, Smartphone as SmartphoneIcon, Sparkles as SparklesIcon } from 'lucide-react'
import TopBar1 from '../shared/TopBar1'

export default function Screen07() {
  return (
    <div data-name={"競品缺口與專家問卷"} style={{width: 1440, height: 1496, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"0→1・等你寄出問卷"}</div>
            </div>
          </div>
          <div data-name={"Nav 專案總覽"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"專案總覽"}</div>
          </div>
          <div data-name={"Nav 產品需求"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"產品需求"}</div>
          </div>
          <div data-name={"Nav 研究中心"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"競品與產品機會點"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"4 個競品・1,240 則商店評價・4 件事 AI 答不出來"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF00", borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Competitor Matrix"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Header Row"} style={{alignSelf: "stretch", height: 48, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 #18171C1F", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"功能"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"用藥小幫手"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"藥袋通"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"MedNote"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"藥局 LINE"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 #18171C1F", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"本案概念"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"拍藥袋找藥"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Partial Mark"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 1.5px var(--text-secondary)", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 7.00 0.00 A 7.0 7.0 0 0 0 7.00 14.00 L 7.0 7.0 Z" fill="var(--text-secondary)" /></svg>
                </div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"白話說明吃法"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Partial Mark"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 1.5px var(--text-secondary)", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 7.00 0.00 A 7.0 7.0 0 0 0 7.00 14.00 L 7.0 7.0 Z" fill="var(--text-secondary)" /></svg>
                </div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"劑量提醒"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"長輩能自己用"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Partial Mark"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 1.5px var(--text-secondary)", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 7.00 0.00 A 7.0 7.0 0 0 0 7.00 14.00 L 7.0 7.0 Z" fill="var(--text-secondary)" /></svg>
                </div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <CheckIcon size={17} style={{width: 17, height: 17, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"待驗證"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"子女遠端協助"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Partial Mark"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 1.5px var(--text-secondary)", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 7.00 0.00 A 7.0 7.0 0 0 0 7.00 14.00 L 7.0 7.0 Z" fill="var(--text-secondary)" /></svg>
                </div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"後續"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"語音操作"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"後續"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 46, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 136, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px 0px 24px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"最常見抱怨"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"找不到藥"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"字太小"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"條碼掃不到"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"回覆慢"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "#F7F7F5", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <MinusIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
            <div data-name={"Matrix Legend"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "12px 24px 14px 24px"}}>
              <div data-name={"Legend Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"有"}</div>
              </div>
              <div data-name={"Legend Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div data-name={"Partial Mark"} style={{width: 14, height: 14, position: "relative", flexShrink: 0}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 14, height: 14, boxShadow: "inset 0 0 0 1.5px var(--text-secondary)", borderRadius: "50%"}} />
                  <svg style={{position: "absolute", left: 0, top: 0, width: 14, height: 14}} viewBox="0 0 14 14" overflow="visible"><path d="M 7.00 0.00 A 7.0 7.0 0 0 0 7.00 14.00 L 7.0 7.0 Z" fill="var(--text-secondary)" /></svg>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"部分做到"}</div>
              </div>
              <div data-name={"Legend Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <MinusIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"沒有"}</div>
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"依官方說明與 1,240 則商店評價整理"}</div>
            </div>
          </div>
          <div data-name={"Opportunities"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF00", boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"產品機會點"}</div>
            <div data-name={"Opportunity Cards"} style={{alignSelf: "stretch", height: 184, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
              <div data-name={"Opportunity Card"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Opportunity Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"機會 1"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"沒有產品讓長輩不打字就找到藥"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"待訪談驗證：長輩願意自己拍藥袋嗎？"}</div>
                </div>
                <div data-name={"Pain Source"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <CornerDownLeftIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"痛點 1・128 則"}</div>
                </div>
              </div>
              <div data-name={"Opportunity Card"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Opportunity Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"機會 2"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"吃法都用縮寫，沒有人講成一句白話。"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"待專家問卷驗證：白話吃法要藥師審過嗎？"}</div>
                </div>
                <div data-name={"Pain Source"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <CornerDownLeftIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"痛點 2・96 則"}</div>
                </div>
              </div>
              <div data-name={"Opportunity Card"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Opportunity Copy"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"機會 3"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"沒有人處理「子女不在身邊」的時候。"}</div>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"待專家問卷驗證：子女代設，藥局端做得到嗎？"}</div>
                </div>
                <div data-name={"Pain Source"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <CornerDownLeftIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"痛點 3・81 則"}</div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Expert Survey"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF00", boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div data-name={"Survey Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"專家問卷"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"AI 答不出來的 4 件事，交給真人專家回答"}</div>
            </div>
            <div data-name={"Survey Columns"} style={{alignSelf: "stretch", height: 556, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
              <div data-name={"Gap Survey"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 16}}>
                <div data-name={"Gap Survey Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 0px 4px 2px"}}>
                  <div data-name={"Gap Survey Title"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"缺口與問卷題目"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"6 個缺口・問 4 題・約 4 分鐘"}</div>
                  </div>
                  <div data-name={"AI Draft Tag"} style={{height: 24, position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "0px 10px"}}>
                    <SparklesIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"題目由 AI 草擬"}</div>
                  </div>
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--error)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"藥袋哪些欄位最常看錯？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--error)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"資訊缺口，建議詢問"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"Q1"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥袋上最常被長輩看錯的 3 個欄位是什麼？"}</div>
                  <PencilIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--error)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"辨識錯了，責任在誰？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--error)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"資訊缺口，建議詢問"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"Q2"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥袋辨識錯了，您認為責任該由誰承擔？"}</div>
                  <PencilIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"白話吃法要藥師審過嗎？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"只有 AI 模擬"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"Q3"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"把吃法改寫成白話，需要藥師逐筆審過嗎？"}</div>
                  <PencilIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"子女代設，藥局做得到嗎？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"只有 AI 模擬"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"Q4"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"子女替長輩代設提醒，藥局端配合得了嗎？"}</div>
                  <PencilIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"長輩一天吃幾種慢性病藥？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"證據充足"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"不問專家，公開資料已經答得出來"}</div>
                </div>
                <div data-name={"Gap Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "10px 12px"}}>
                  <div data-name={"Gap Side"} style={{width: 176, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"搞混的是藥名還是吃法？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"證據充足"}</div>
                  </div>
                  <ArrowRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre-wrap"}}>{"不問專家，公開資料已經答得出來"}</div>
                </div>
                <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"邀請：藥師 2 位（連結免註冊，7 天有效）"}</div>
              </div>
              <div data-name={"Phone Preview Column"} style={{width: 232, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                <div data-name={"Phone Preview Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 2px"}}>
                  <SmartphoneIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div data-name={"Phone Preview Title"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"問卷手機預覽"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"專家收到的樣子"}</div>
                  </div>
                </div>
                <div data-name={"Expert Phone"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", background: "var(--action-primary)", borderRadius: 34, display: "flex", flexDirection: "column", alignItems: "flex-start", padding: 8}}>
                  <div data-name={"Phone Screen"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 27, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "22px 16px 18px 16px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"ProdVigator・專家問卷"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"林藥師您好"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"只要 4 分鐘，您的專業會補上這個專案的 4 個缺口。"}</div>
                    <div data-name={"Progress Track"} style={{alignSelf: "stretch", height: 4, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 2, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                      <div style={{width: 46, height: 4, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 2}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"1 / 4"}</div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"藥袋上最常被長輩看錯的 3 個欄位是什麼？"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"這題會補：常見誤讀"}</div>
                    <div data-name={"Answer Box"} style={{alignSelf: "stretch", height: 88, position: "relative", flexShrink: 0, borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: 10}}>
                      <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"用法寫 BID、TID，長輩常以為是藥名…"}</div>
                    </div>
                    <div data-name={"下一題 Button"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"下一題"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"填完會收到這個專案的彙整摘要，當作小小謝禮。"}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"4 個競品、1,240 則商店評價看完了。沒有一個讓長輩不打字就找到藥。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"想知道的 6 件事，我先查到 2 件。剩 4 件公開資料找不到，才需要問專家。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"為什麼不 6 題都問？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"藥師的時間很貴。查得到的我先查，答案標成 AI 推測，你隨時可以改成要問。"}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"要把這 4 題寄給 2 位藥師，用問卷進行假設驗證嗎？"}</div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"題目看過沒問題的話，我就寄出。"}</div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"直接進行訪談"}</div>
                </div>
                <div data-name={"寄出問卷 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"寄出問卷"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"整理好競品與 4 題問卷"}</div>
                <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
