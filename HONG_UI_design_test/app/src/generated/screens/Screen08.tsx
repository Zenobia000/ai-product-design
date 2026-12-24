import { ArrowRight as ArrowRightIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronRight as ChevronRightIcon, ClipboardList as ClipboardListIcon, CornerDownLeft as CornerDownLeftIcon, FileText as FileTextIcon, Mic as MicIcon, Music as MusicIcon, Plus as PlusIcon, Share as ShareIcon, Video as VideoIcon, X as XIcon } from 'lucide-react'
import ProjectNav1 from '../shared/ProjectNav1'
import TopBar1 from '../shared/TopBar1'

export default function Screen08() {
  return (
    <div data-name={"真人證據與證言回查"} style={{width: 1440, height: 720, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
            <div data-name={"Key Figures"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
              <div data-name={"Figure 覺得自己查藥很難"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"7"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"／10 位"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"覺得自己查藥很難"}</div>
              </div>
              <div data-name={"Figure 說藥名太像、記不住"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"6"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"位"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"說藥名太像、記不住"}</div>
              </div>
              <div data-name={"Figure 最靠顏色和形狀認藥"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-page)", borderRadius: 14, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "12px 14px"}}>
                <div data-name={"Figure Value Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 4, alignItems: "flex-end"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 26, fontWeight: 800, whiteSpace: "pre"}}>{"1.4"}</div>
                  <div data-name={"Figure Unit Wrap"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 5px 0px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"平均排名"}</div>
                  </div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"最靠顏色和形狀認藥"}</div>
              </div>
            </div>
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
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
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
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"這則還沒複核，所以結論先標待複核。"}</div>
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
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"直接採納並進行下一步"}</div>
                </div>
                <div data-name={"採納結論 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"開啟報告"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"整理好 6 則證據"}</div>
                <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
