import { Check as CheckIcon, CheckCheck as CheckCheckIcon, ChevronDown as ChevronDownIcon, ChevronRight as ChevronRightIcon, CornerDownLeft as CornerDownLeftIcon, Lock as LockIcon, Mic as MicIcon, Plus as PlusIcon, Share as ShareIcon } from 'lucide-react'
import Column1 from '../shared/Column1'
import ProjectRow4 from '../shared/ProjectRow4'
import TopBar4 from '../shared/TopBar4'

export default function Screen31() {
  return (
    <div data-name={"決策紀錄"} style={{width: 1440, height: 900, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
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
          <ProjectRow4 />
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
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"測試驗證"}</div>
            <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
          </div>
          <div data-name={"Nav 決策紀錄"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"決策紀錄"}</div>
          </div>
          <div data-name={"Nav 交付文件"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, borderRadius: 12, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px 0px 36px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-nav)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"交付文件"}</div>
          </div>
        </div>
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"決策紀錄"}</div>
              <div data-name={"Subline"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"5 次決定・不能刪也不能改，要改主意就做一筆新的"}</div>
              </div>
            </div>
            <div data-name={"匯出 Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFFFF00", borderRadius: 999, boxShadow: "inset 0 0 0 1px #FFFFFF00", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
              <ShareIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
            </div>
          </div>
          <div data-name={"Decision Log Table"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", alignItems: "flex-start", padding: "8px 12px 12px 12px"}}>
            <div data-name={"Header Row"} style={{alignSelf: "stretch", height: 40, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 #18171C1F", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"時間"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"決定了什麼"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"結果"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"誰"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"依據"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"12/12 10:20"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"改版原型可以拿去複測嗎"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"採納"}</div>
                </div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"你"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"1 則"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 0 0 1px var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"12/11 14:32"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <ChevronDownIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"選一個方案進入開發"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"採納 A"}</div>
                </div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"你"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"2 則"}</div>
              </div>
            </div>
            <div data-name={"Expanded Wrap"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 14px 0px"}}>
              <div data-name={"Frozen Decision"} style={{flex: "1 1 0", minWidth: 0, position: "relative", background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
                <div data-name={"Frozen Header"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
                  <LockIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"當時的決策卡片・內容凍結"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"專案版本 v1.0"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 800, whiteSpace: "pre"}}>{"選一個方案進入開發"}</div>
                <div data-name={"Options"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                  <div data-name={"Option A"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1.5px var(--evidence-human)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 14px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"A"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"流程精簡"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"快，3 步問完。長輩可能漏看劑量提醒。"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                    <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                      <CheckIcon size={13} style={{width: 13, height: 13, position: "relative", flexShrink: 0, color: "var(--success)"}} />
                      <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"你採納了這個"}</div>
                    </div>
                  </div>
                  <div data-name={"Option B"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 12, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 14px"}}>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"B"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"引導式操作"}</div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"穩，多 2 步。熟手會嫌慢。"}</div>
                    <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  </div>
                </div>
                <div data-name={"Evidence Columns"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 24, alignItems: "flex-start"}}>
                  <div data-name={"依據 Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
                    <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"依據"}</div>
                      <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                      </div>
                      <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
                    </div>
                    <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"初測 5 位裡，4 位卡在「選藥」這一步。"}</div>
                  </div>
                  <Column1 />
                </div>
                <div data-name={"Frozen Footer"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "12px 0px 0px 0px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"你在 12/11 14:32 採納方案 A・之後做了開發原型 v2.1"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看那一版"}</div>
                </div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"12/10 09:05"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"研究結論可以往下走嗎"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--success-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--success)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"採納"}</div>
                </div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究員・林"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"5 則"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"12/09 16:40"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"目標客群先鎖長輩"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"修改"}</div>
                </div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"你"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"3 則"}</div>
              </div>
            </div>
            <div data-name={"Data Row"} style={{alignSelf: "stretch", height: 52, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
              <div data-name={"Cell"} style={{width: 124, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Manrope', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"12/09 11:15"}</div>
              </div>
              <div data-name={"Cell"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"競品清單夠了嗎"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"理由：少了藥局自己的 app"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 100, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--error-bg)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--error)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"駁回"}</div>
                </div>
              </div>
              <div data-name={"Cell"} style={{width: 116, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"你"}</div>
              </div>
              <div data-name={"Cell"} style={{width: 76, alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 12px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"1 則"}</div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div data-name={"User Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "flex-end"}}>
              <div data-name={"User Bubble"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: "18px 18px 6px 18px", display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "10px 14px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"上次為什麼選 A？"}</div>
              </div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"12/11 你採納方案 A。當時的依據是初測 4 位卡在「選藥」。"}</div>
            <div data-name={"Evidence Reply"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                </div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"看證言"}</div>
              </div>
              <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"「我不知道要選哪一顆，名字都長得很像。」"}</div>
            </div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"那時還沒驗證的是長輩會不會漏看劑量。複測後還有 2 位漏看。"}</div>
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
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"複測報告已交叉檢查"}</div>
                <CheckCheckIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
