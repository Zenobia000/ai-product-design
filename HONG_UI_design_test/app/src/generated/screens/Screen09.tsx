import { ArrowRight as ArrowRightIcon, ArrowUpDown as ArrowUpDownIcon, Check as CheckIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronRight as ChevronRightIcon, ClipboardList as ClipboardListIcon, CornerDownLeft as CornerDownLeftIcon, FileText as FileTextIcon, MessageCircle as MessageCircleIcon, Mic as MicIcon, Music as MusicIcon, Play as PlayIcon, Plus as PlusIcon, Share as ShareIcon, Star as StarIcon, Video as VideoIcon, X as XIcon } from 'lucide-react'
import ProjectNav1 from '../shared/ProjectNav1'
import TopBar1 from '../shared/TopBar1'

export default function Screen09() {
  return (
    <div data-name={"真人證據與證言回查"} style={{width: 1440, height: 1529, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar1 />
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <ProjectNav1 />
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"研究報告"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"1 份報告・5 個已上傳檔案"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF00", borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Report Entry"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: "24px 28px"}}>
            <div data-name={"Entry Top"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
              <div data-name={"Entry Icon"} style={{width: 56, height: 56, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 16, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <ClipboardListIcon size={26} style={{width: 26, height: 26, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
              </div>
              <div data-name={"Entry Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"需求驗證結果"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"v1・3 題・10 份回覆・6 則證據"}</div>
              </div>
              <ChevronRightIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"多數人卡在「選藥」這一步。"}</div>
            <div data-name={"Entry Bottom"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div data-name={"Entry Tag"} style={{height: 30, position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"1 則待複核"}</div>
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"開啟報告 Button"} style={{height: 44, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 18px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"開啟報告"}</div>
                <ArrowRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
              </div>
            </div>
          </div>
          <div data-name={"Uploaded Files"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
            <div data-name={"Files Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"已上傳檔案"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"5 個・只在你們的環境裡處理"}</div>
            </div>
            <div data-name={"File Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "8px 10px"}}>
                <MusicIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"訪談錄音_陳阿姨.mp3"}</div>
                <XIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "8px 10px"}}>
                <MusicIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"訪談錄音_林先生.mp3"}</div>
                <XIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "8px 10px"}}>
                <VideoIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"試用錄影_P03.mp4"}</div>
                <XIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
            <div data-name={"File Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "8px 10px"}}>
                <FileTextIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"逐字稿_陳阿姨.md"}</div>
                <XIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"File Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "8px 10px"}}>
                <FileTextIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"逐字稿_林先生.md"}</div>
                <XIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
              <div data-name={"Upload Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 8, outline: "1px dashed var(--border-strong)", outlineOffset: -1, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "8px 12px"}}>
                <PlusIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"上傳檔案"}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div style={{position: "absolute", left: 0, top: 0, width: 1440, height: 1529, background: "#18171C80"}} />
      <div data-name={"Report Modal"} style={{position: "absolute", left: 116, top: 48, width: 1208, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "0px 24px 64px 0px #18171C4D", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
        <div data-name={"Modal Header"} style={{alignSelf: "stretch", height: 68, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 16px 0px 24px"}}>
          <div data-name={"Modal Icon"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
            <ClipboardListIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
          </div>
          <div data-name={"Modal Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"需求驗證結果"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"3 題・10 份回覆・6 則證據・1 則待複核"}</div>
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
            <div data-name={"Survey Header"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "14px 18px"}}>
              <div data-name={"Survey Icon"} style={{width: 36, height: 36, position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <ClipboardListIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-brand)"}} />
              </div>
              <div data-name={"Survey Copy"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"需求驗證問卷"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"3 題・10 份回覆・訪談 5 場、試用 5 場"}</div>
              </div>
              <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 10 位"}</div>
              </div>
            </div>
            <div data-name={"Conclusion"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "22px 24px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"結論"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 700, whiteSpace: "pre"}}>{"多數人卡在「選藥」這一步：藥名太像，他們靠顏色和形狀認藥。"}</div>
            </div>
            <div data-name={"Question Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
              <div data-name={"Question 1"} style={{flex: "1 1 0", minWidth: 0, height: 380, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "18px 16px"}}>
                <div data-name={"Question Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 8, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "3px 9px"}}>
                  <StarIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"題目 1"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"自己查一顆藥怎麼吃，有多容易？"}</div>
                <div data-name={"Rating Columns"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 5, alignItems: "flex-start"}}>
                  <div data-name={"Rating Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Rating Box"} style={{alignSelf: "stretch", height: 108, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 8, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "flex-end", overflow: "hidden"}}>
                      <div data-name={"Rating Value"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 10, fontWeight: 500, whiteSpace: "pre"}}>{"(30%)"}</div>
                      </div>
                      <div style={{alignSelf: "stretch", height: 48, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: "6px 6px 0px 0px"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"1"}</div>
                  </div>
                  <div data-name={"Rating Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Rating Box"} style={{alignSelf: "stretch", height: 108, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 8, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "flex-end", overflow: "hidden"}}>
                      <div data-name={"Rating Value"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"4"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 10, fontWeight: 500, whiteSpace: "pre"}}>{"(40%)"}</div>
                      </div>
                      <div style={{alignSelf: "stretch", height: 64, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: "6px 6px 0px 0px"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"2"}</div>
                  </div>
                  <div data-name={"Rating Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Rating Box"} style={{alignSelf: "stretch", height: 108, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 8, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "flex-end", overflow: "hidden"}}>
                      <div data-name={"Rating Value"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 10, fontWeight: 500, whiteSpace: "pre"}}>{"(20%)"}</div>
                      </div>
                      <div style={{alignSelf: "stretch", height: 32, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: "6px 6px 0px 0px"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"3"}</div>
                  </div>
                  <div data-name={"Rating Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Rating Box"} style={{alignSelf: "stretch", height: 108, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 8, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "flex-end", overflow: "hidden"}}>
                      <div data-name={"Rating Value"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 10, fontWeight: 500, whiteSpace: "pre"}}>{"(10%)"}</div>
                      </div>
                      <div style={{alignSelf: "stretch", height: 16, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: "6px 6px 0px 0px"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"4"}</div>
                  </div>
                  <div data-name={"Rating Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "center"}}>
                    <div data-name={"Rating Box"} style={{alignSelf: "stretch", height: 108, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 8, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", justifyContent: "flex-end", overflow: "hidden"}}>
                      <div data-name={"Rating Value"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", alignItems: "center"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"0"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 10, fontWeight: 500, whiteSpace: "pre"}}>{"(0%)"}</div>
                      </div>
                      <div style={{width: 1, height: 8, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"5"}</div>
                  </div>
                </div>
                <div data-name={"Rating Scale"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "space-between"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"很難"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"普通"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"很容易"}</div>
                </div>
                <div data-name={"Rating Summary"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"7 位給 1–2 分，覺得自己查很難。"}</div>
                  <div data-name={"Summary Foot"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "space-between"}}>
                    <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 7 位"}</div>
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Question 2"} style={{flex: "1 1 0", minWidth: 0, height: 380, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "18px 16px"}}>
                <div data-name={"Question Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 8, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "3px 9px"}}>
                  <ArrowUpDownIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"題目 2"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"認藥的時候，最靠什麼？（排序）"}</div>
                <div data-name={"Rank Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 10px"}}>
                  <div data-name={"Rank Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"顏色和形狀"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"平均 1.4"}</div>
                </div>
                <div data-name={"Rank Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 10px"}}>
                  <div data-name={"Rank Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"藥袋上的字"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"平均 2.1"}</div>
                </div>
                <div data-name={"Rank Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 10px"}}>
                  <div data-name={"Rank Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"家人提醒"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"平均 2.9"}</div>
                </div>
                <div data-name={"Rank Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 10, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 10px"}}>
                  <div data-name={"Rank Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 6, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"4"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"藥名"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"平均 3.6"}</div>
                </div>
              </div>
              <div data-name={"Question 3"} style={{flex: "1 1 0", minWidth: 0, height: 380, position: "relative", background: "var(--bg-surface)", borderRadius: 20, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "18px 16px"}}>
                <div data-name={"Question Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 8, display: "flex", flexDirection: "row", gap: 5, alignItems: "center", padding: "3px 9px"}}>
                  <MessageCircleIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"題目 3"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"查藥的時候，什麼最卡？（開放）"}</div>
                <div data-name={"Theme Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                  <div data-name={"Theme Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"藥名太像，記不住"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"6 位"}</div>
                  </div>
                  <div data-name={"Theme Track"} style={{alignSelf: "stretch", height: 6, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div style={{width: 130, height: 6, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                  </div>
                </div>
                <div data-name={"Theme Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                  <div data-name={"Theme Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"字太小，看不清楚"}</div>
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 700, whiteSpace: "pre"}}>{"待複核"}</div>
                    </div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"5 位"}</div>
                  </div>
                  <div data-name={"Theme Track"} style={{alignSelf: "stretch", height: 6, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div style={{width: 109, height: 6, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                  </div>
                </div>
                <div data-name={"Theme Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                  <div data-name={"Theme Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"不知道要選哪一顆"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"4 位"}</div>
                  </div>
                  <div data-name={"Theme Track"} style={{alignSelf: "stretch", height: 6, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div style={{width: 87, height: 6, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                  </div>
                </div>
                <div data-name={"Theme Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                  <div data-name={"Theme Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"劑量單位看不懂"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"2 位"}</div>
                  </div>
                  <div data-name={"Theme Track"} style={{alignSelf: "stretch", height: 6, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                    <div style={{width: 43, height: 6, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                  </div>
                </div>
                <div data-name={"Theme Quote"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "column", gap: 4, alignItems: "flex-start", padding: "10px 12px"}}>
                  <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"「我不知道要選哪一顆，名字都長得很像。上次那個白色的，我就是看顏色拿的。」"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"第 2 位受訪者・試用 03:12"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Filters"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "center"}}>
              <div data-name={"Filter Pill"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"全部 6"}</div>
              </div>
              <div data-name={"Filter Pill"} style={{height: 36, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"真人 4"}</div>
              </div>
              <div data-name={"Filter Pill"} style={{height: 36, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"AI 推測 2"}</div>
              </div>
              <div data-name={"Filter Pill"} style={{height: 36, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"待複核 1"}</div>
              </div>
              <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
              <div data-name={"Round Select"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"輪次：全部"}</div>
                <ChevronDownIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
              </div>
            </div>
            <div data-name={"Evidence Table"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", padding: "8px 12px 12px 12px"}}>
              <div data-name={"Header Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 #18171C1F", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"結論"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"來源"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"輪次"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"版本"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"狀態"}</div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"「字太小，我都用猜的」"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 1 位"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"試用"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"v1"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--warning-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--warning)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"待複核"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1px var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronDownIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"4 位卡在「選藥」這一步"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"試用"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"v1"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"可用"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Expanded Wrap"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 14px 0px"}}>
                <div data-name={"Quote Detail"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start", padding: 16}}>
                  <div data-name={"Media Clip"} style={{width: 248, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start"}}>
                    <div data-name={"Clip Frame"} style={{alignSelf: "stretch", height: 140, position: "relative", flexShrink: 0, background: "#29262F", borderRadius: 12, display: "flex", flexDirection: "column", gap: 8, alignItems: "center", justifyContent: "center"}}>
                      <div data-name={"Play"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                        <PlayIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "#18171C"}} />
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFFB3", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"第 2 位受訪者・螢幕錄影"}</div>
                    </div>
                    <div data-name={"Scrubber"} style={{alignSelf: "stretch", height: 6, position: "relative", flexShrink: 0, background: "#E2E2DE", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                      <div style={{width: 62, height: 6, position: "relative", flexShrink: 0, background: "#E2E2DE00"}} />
                      <div style={{width: 38, height: 6, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999}} />
                    </div>
                    <div data-name={"Clip Time"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"03:12 – 03:31"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"全長 12:40"}</div>
                    </div>
                  </div>
                  <div data-name={"Quote Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start"}}>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 700, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"「我不知道要選哪一顆，名字都長得很像。上次那個白色的，我就是看顏色拿的。」"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"第 2 位受訪者・試用・任務「查到一顆藥怎麼吃」"}</div>
                    <div data-name={"Consent Meta"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
                      <div data-name={"Meta 同意範圍"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"同意範圍"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"專案內部＋交付摘要"}</div>
                      </div>
                      <div data-name={"Meta 審核人"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"審核人"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"研究員・林"}</div>
                      </div>
                      <div data-name={"Meta 處理方式"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"處理方式"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"機敏・地端處理"}</div>
                      </div>
                    </div>
                    <div data-name={"Clip Actions"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                        <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                        <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"片段已核可"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"AI 建議起訖，研究員已對過原文與畫面"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", height: 1, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"Clip Buttons"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                      <div data-name={"調整片段 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 16px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"調整片段"}</div>
                      </div>
                      <div data-name={"看另外 3 位 Button"} style={{height: 36, position: "relative", flexShrink: 0, borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 14px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看另外 3 位"}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"藥名太像，靠顏色和形狀認藥"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 3 位"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"訪談"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"—"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"可用"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"競品都要先打出完整藥名"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"競品 4 家"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"競品"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"—"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"可用"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"長輩可能漏看劑量提醒"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"預檢"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"v1"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒驗證"}</div>
                  </div>
                </div>
              </div>
              <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"子女願意代付訂閱"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 132, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                  </div>
                </div>
                <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"—"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 64, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"—"}</div>
                </div>
                <div data-name={"Cell"} style={{width: 108, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒驗證"}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
              <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
                <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                  <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"等你決定"}</div>
                </div>
                <div data-name={"Decision Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "4px 0px 0px 0px"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 17, fontWeight: 800, lineHeight: 1.4, whiteSpace: "pre-wrap"}}>{"要用此研究結論開始設計產品嗎？"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"還有 1 則證言待複核。要先採納這個結論往下走嗎？"}</div>
                <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                  <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                  </div>
                  <div data-name={"採納結論 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"採納結論"}</div>
                  </div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"訪談和試用都整理好了。有 1 則證言還沒複核，我放在最上面。"}</div>
              <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
                <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"上次說看不懂劑量的是哪一位？"}</div>
                </div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"是第 3 位受訪者，在試用說的。"}</div>
              <div data-name={"Evidence Reply"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
                <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 1 位"}</div>
                  </div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"「字太小，我都用猜的。」試用 05:48"}</div>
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
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"整理好 6 則證據"}</div>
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
