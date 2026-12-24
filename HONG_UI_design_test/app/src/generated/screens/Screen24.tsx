import { ArrowLeft as ArrowLeftIcon, Check as CheckIcon, ChevronDown as ChevronDownIcon, Circle as CircleIcon, CircleCheck as CircleCheckIcon, CircleDot as CircleDotIcon, CornerDownLeft as CornerDownLeftIcon, EyeOff as EyeOffIcon, Lock as LockIcon, Mic as MicIcon, Pause as PauseIcon, Plus as PlusIcon, SkipBack as SkipBackIcon, SkipForward as SkipForwardIcon } from 'lucide-react'
import TopBar4 from '../shared/TopBar4'

export default function Screen24() {
  return (
    <div data-name={"轉錄與去識別化"} style={{width: 1440, height: 1128, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1→100・等你確認遮蔽"}</div>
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"轉錄與去識別化"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"第 4 場・全部 5 場共 14 處建議・已確認 9 處"}</div>
              </div>
            </div>
            <div data-name={"全部照建議 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"全部照建議"}</div>
            </div>
          </div>
          <div data-name={"Review Stage"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Review Progress"} style={{alignSelf: "stretch", height: 4, position: "relative", flexShrink: 0, background: "var(--bg-muted)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div style={{width: 496, height: 4, position: "relative", flexShrink: 0, background: "var(--evidence-human)"}} />
            </div>
            <div data-name={"Canvas Wrap"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 10px 0px 10px"}}>
              <div data-name={"Review Canvas"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 14, alignItems: "center", padding: "26px 24px 24px 24px"}}>
                <div data-name={"Session Video"} style={{width: 380, height: 228, position: "relative", flexShrink: 0, background: "url('/images/session-video.png') center / cover no-repeat", borderRadius: 16, boxShadow: "0px 8px 24px 0px #18171C29", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
                  <div style={{position: "absolute", left: 0, top: 0, width: 380, height: 228, backdropFilter: "blur(7px)", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Video Label"} style={{position: "absolute", left: 12, top: 12, background: "#00000080", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "4px 10px"}}>
                    <EyeOffIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"受訪者 4・臉部已模糊"}</div>
                  </div>
                </div>
                <div data-name={"Speaking Pill"} style={{height: 22, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "var(--text-primary)", borderRadius: "50%"}} />
                  <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "var(--text-primary)", borderRadius: "50%"}} />
                  <div style={{width: 4, height: 4, position: "relative", flexShrink: 0, background: "var(--text-primary)", borderRadius: "50%"}} />
                </div>
                <div data-name={"Suggestion Actions"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div data-name={"遮蔽 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 22px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"人臉模糊處理"}</div>
                  </div>
                  <div data-name={"不用遮 Button"} style={{height: 40, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"不用人臉模糊"}</div>
                  </div>
                </div>
              </div>
            </div>
            <div data-name={"Control Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "12px 18px"}}>
              <div data-name={"Bar Left"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"第 4 場・逐字稿對照"}</div>
              </div>
              <div data-name={"Playback Controls"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                <div data-name={"Control Button"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <SkipBackIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                </div>
                <div data-name={"Control Button"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <PauseIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                </div>
                <div data-name={"Control Button"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                  <SkipForwardIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                </div>
              </div>
              <div data-name={"Bar Right"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", justifyContent: "flex-end"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <LockIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒外送"}</div>
                </div>
                <div style={{width: 7, height: 7, position: "relative", flexShrink: 0, background: "#E5484D", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"03:18 / 21:30"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Review Tabs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", alignItems: "flex-start", overflow: "hidden"}}>
            <div data-name={"Review Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-surface)", boxShadow: "inset 0 2px 0 0 var(--text-primary)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"逐字稿"}</div>
            </div>
            <div data-name={"Review Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"待確認 5 處"}</div>
            </div>
            <div data-name={"Review Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"已確認 9 處"}</div>
            </div>
            <div data-name={"Review Tab"} style={{flex: "1 1 0", minWidth: 0, height: 46, position: "relative", background: "var(--bg-well)", boxShadow: "inset 1px 0 0 0 var(--border-card)", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"影片遮蔽"}</div>
            </div>
          </div>
          <div data-name={"Redaction Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
            <div data-name={"Redaction Transcript"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "18px 20px"}}>
              <div data-name={"Redaction Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"逐字稿・第 4 場"}</div>
                <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <LockIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒外送"}</div>
                </div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"03:10"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"我叫"}</div>
                <div data-name={"Redacted Mark"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"［姓名］"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"，今年 71。"}</div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"03:18"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"都在"}</div>
                <div data-name={"Suggested Mark"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"仁愛路那間聯合診所"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"地點"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"拿藥。"}</div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"03:31"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"病歷號是"}</div>
                <div data-name={"Redacted Mark"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"［病歷號］"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"，藥袋上有。"}</div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"04:02"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"我女兒"}</div>
                <div data-name={"Suggested Mark"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"小芸"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"姓名"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"週末才回來。"}</div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"04:20"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"電話你記一下，"}</div>
                <div data-name={"Suggested Mark"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"0912-345-…"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"電話"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"。"}</div>
              </div>
              <div data-name={"Redaction Line"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
                <div style={{width: 44, position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre-wrap"}}>{"04:41"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"藥是"}</div>
                <div data-name={"Redacted Mark"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "1px 7px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"［姓名］"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"開的，吃三年了。"}</div>
              </div>
              <div data-name={"Video Redaction"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "12px 0px 0px 0px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"影片已套用"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"臉部模糊・畫面裡藥袋上的姓名"}</div>
              </div>
            </div>
            <div data-name={"Redaction Side"} style={{width: 280, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start"}}>
              <div data-name={"Data Path"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "18px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, whiteSpace: "pre"}}>{"資料路徑"}</div>
                <div data-name={"Path Step"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                  <CircleCheckIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div data-name={"Path Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"地端轉錄"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"5 場完成"}</div>
                  </div>
                </div>
                <div data-name={"Path Step"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                  <CircleDotIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
                  <div data-name={"Path Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"地端遮蔽"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"等你確認 5 處"}</div>
                  </div>
                </div>
                <div data-name={"Path Step"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
                  <CircleIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "#AEADB8"}} />
                  <div data-name={"Path Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"送去分析"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"遮蔽確認後才送"}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"5 場都轉成逐字稿了。我標了 14 處可能是個資。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"第 4 場上次遮到一半逾時，這次遮完了。"}</div>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"診所名稱也要遮嗎？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"那間診所會讓人認出她，我建議遮。要不要由你決定。"}</div>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
              </div>
              <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"遮蔽結果可以送去分析嗎？"}</div>
              </div>
              <div data-name={"Decision Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"已確認 9／14 處。剩下 5 處是 AI 的建議，地點類最容易誤判。"}</div>
              </div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                </div>
                <div data-name={"確認並送出 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"確認並送出"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"遮蔽建議等你確認"}</div>
                <CheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
