import { Figma as FigmaIcon } from '../../icons'
import { ArrowLeft as ArrowLeftIcon, Check as CheckIcon, ChevronDown as ChevronDownIcon, CornerDownLeft as CornerDownLeftIcon, FileArchive as FileArchiveIcon, FileCode as FileCodeIcon, Link as LinkIcon, Mic as MicIcon, Plus as PlusIcon, Upload as UploadIcon, X as XIcon } from 'lucide-react'
import TopBar3 from '../shared/TopBar3'

export default function Screen14() {
  return (
    <div data-name={"AI 內測（受測人設）"} style={{width: 1440, height: 815, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar3 />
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
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1→100・等你上傳產品介面"}</div>
            </div>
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
          <div data-name={"Nav 開發原型"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 12, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"開發原型"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"上傳你的產品介面"}</div>
              </div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"AI 受測者和真人都會用這份介面來測・檔案只在你們的環境裡處理"}</div>
              </div>
            </div>
          </div>
          <div data-name={"Interface Upload"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Card Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div data-name={"Step Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"產品介面"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"HTML 檔和 Figma 擇一，也可以兩個都給"}</div>
            </div>
            <div data-name={"Upload Options"} style={{alignSelf: "stretch", height: 240, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
              <div data-name={"HTML Upload"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1.5px var(--action-primary)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 16}}>
                <div data-name={"Option Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <FileCodeIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"上傳 HTML 檔"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                    <CheckIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"已上傳 1 個"}</div>
                  </div>
                </div>
                <div data-name={"Drop Zone"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-page)", borderRadius: 12, outline: "1.5px dashed var(--border-strong)", outlineOffset: -1.5, display: "flex", flexDirection: "column", gap: 6, alignItems: "center", padding: "18px 16px"}}>
                  <UploadIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"把檔案拖進來，或點這裡選檔"}</div>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{".html 或 .zip・單檔 50 MB 以內"}</div>
                </div>
                <div data-name={"Uploaded File"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "10px 12px"}}>
                  <FileArchiveIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  <div data-name={"File Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"藥問就問_v1.0.zip"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"3 個頁面・1.2 MB・首頁 index.html"}</div>
                  </div>
                  <XIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                </div>
              </div>
              <div data-name={"Figma Link"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 16}}>
                <div data-name={"Option Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <FigmaIcon size={18} style={{width: 18, height: 18, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"貼上 Figma 連結"}</div>
                </div>
                <div data-name={"Figma URL Field"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 14px"}}>
                  <LinkIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"https://www.figma.com/design/…"}</div>
                </div>
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"貼設計檔或原型（Prototype）的連結都可以。請先把檢視權限開成「知道連結的人」，不然我讀不到畫面。"}</div>
                <div data-name={"讀取 Figma Button"} style={{height: 36, position: "relative", flexShrink: 0, opacity: 0.5, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"讀取畫面"}</div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Product Description"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
            <div data-name={"Card Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
              <div data-name={"Step Dot"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
              </div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"產品描述"}</div>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"讓我們知道這個產品在做什麼"}</div>
            </div>
            <div data-name={"Description Field"} style={{alignSelf: "stretch", height: 150, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 14, boxShadow: "inset 0 0 0 1.5px var(--action-primary)", display: "flex", flexDirection: "column", alignItems: "flex-start", padding: "14px 16px"}}>
              <div data-name={"Description Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"藥問就問是給 65 歲以上、自己管藥的長輩用的查藥 App。拍藥袋或輸入藥名，就能看到這顆藥怎麼吃、一天吃幾次。這次最想知道：長輩能不能自己在 3 步內查到一顆藥的吃法。"}</div>
              </div>
              <div data-name={"Field Footer"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"92／500 字"}</div>
              </div>
            </div>
            <div data-name={"Prompt Chips"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"可以寫這些"}</div>
              <div data-name={"Prompt Chip"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "4px 10px"}}>
                <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"給誰用"}</div>
              </div>
              <div data-name={"Prompt Chip"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "4px 10px"}}>
                <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"解決什麼問題"}</div>
              </div>
              <div data-name={"Prompt Chip"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "4px 10px"}}>
                <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"最想測的任務"}</div>
              </div>
              <div data-name={"Prompt Chip"} style={{position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "4px 10px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"目前做到哪一版"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div data-name={"Decision Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-selected)", borderRadius: 24, boxShadow: "inset 0 0 0 1.5px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start", padding: 18}}>
              <div data-name={"Decision Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 0px 0px 4px"}}>
                <div style={{width: 10, height: 10, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"開始執行"}</div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"已收到 1 個 HTML 檔和產品描述。Figma 連結還沒填，可以之後再補。"}</div>
              <div data-name={"Decision Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "flex-end", padding: "6px 0px 0px 0px"}}>
                <div data-name={"修改 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"暫存"}</div>
                </div>
                <div data-name={"開始內測 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"建立測試計畫"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"等你上傳產品介面"}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
