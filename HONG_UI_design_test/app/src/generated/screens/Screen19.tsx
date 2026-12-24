import { Bell as BellIcon, ChevronDown as ChevronDownIcon, ChevronLeft as ChevronLeftIcon, ChevronRight as ChevronRightIcon, Flame as FlameIcon, Lock as LockIcon, Search as SearchIcon } from 'lucide-react'
import Composer2 from '../shared/Composer2'
import IssueList1 from '../shared/IssueList1'
import ProjectNav3 from '../shared/ProjectNav3'
import ReplayProgress1 from '../shared/ReplayProgress1'
import TestPlan1 from '../shared/TestPlan1'
import TopBar3 from '../shared/TopBar3'

export default function Screen19() {
  return (
    <div data-name={"AI 內測"} style={{width: 1440, height: 1460, position: "relative", flexShrink: 0, background: "var(--bg-surface)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
      <TopBar3 />
      <div data-name={"Body"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <ProjectNav3 />
        <div data-name={"Artifact Area"} style={{flex: "1 1 0", minWidth: 0, alignSelf: "stretch", position: "relative", background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: 28}}>
          <div data-name={"Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center"}}>
            <div data-name={"Title Block"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div data-name={"Title Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 26, fontWeight: 800, letterSpacing: -0.26, lineHeight: 1.25, whiteSpace: "pre"}}>{"AI 內測報告結果"}</div>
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
          <div data-name={"Persona Filter"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"人設"}</div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"全部 6 位"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"獨居阿姨"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"自查伯伯"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"等孫奶奶"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"老花爺爺"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"代拿女兒"}</div>
            </div>
            <div data-name={"Persona Pill"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"謹慎藥師"}</div>
            </div>
          </div>
          <div data-name={"Test Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start"}}>
            <div data-name={"Test Main"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start"}}>
              <div data-name={"Heat Map"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "18px 20px 26px 20px"}}>
                <div data-name={"Heat Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"第 1 頁 選藥"}</div>
                  <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                  <div data-name={"View Select"} style={{height: 34, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                    <FlameIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"卡點熱點圖"}</div>
                    <ChevronDownIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-secondary)"}} />
                  </div>
                </div>
                <div data-name={"Click Stats"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
                  <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"桌機 1280 寬・6 位受測者・3 處卡住・圈越大，卡住的人設越多"}</div>
                </div>
                <div data-name={"Heat Stage"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 16, display: "flex", flexDirection: "row", alignItems: "flex-start", justifyContent: "center", padding: "20px 0px"}}>
                  <div data-name={"Browser"} style={{width: 692, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 12, boxShadow: "0px 8px 24px 0px #18171C1F, inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "column", alignItems: "flex-start", overflow: "hidden"}}>
                    <div data-name={"Browser Chrome"} style={{alignSelf: "stretch", height: 34, position: "relative", flexShrink: 0, background: "#EFEEF2", display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                      <div style={{width: 9, height: 9, position: "relative", flexShrink: 0, background: "#D2D1D8", borderRadius: "50%"}} />
                      <div style={{width: 9, height: 9, position: "relative", flexShrink: 0, background: "#D2D1D8", borderRadius: "50%"}} />
                      <div style={{width: 9, height: 9, position: "relative", flexShrink: 0, background: "#D2D1D8", borderRadius: "50%"}} />
                      <div style={{width: 12, height: 1, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div data-name={"URL Bar"} style={{width: 320, height: 22, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 999, display: "flex", flexDirection: "row", gap: 6, alignItems: "center", padding: "0px 12px"}}>
                        <LockIcon size={10} style={{width: 10, height: 10, position: "relative", flexShrink: 0, color: "#8B8A93"}} />
                        <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"yaowen.app/search"}</div>
                      </div>
                    </div>
                    <div data-name={"Site Nav"} style={{alignSelf: "stretch", height: 48, position: "relative", flexShrink: 0, boxShadow: "inset 0 -1px 0 0 #E9E8EE", display: "flex", flexDirection: "row", gap: 24, alignItems: "center", padding: "0px 28px"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#2D6A63", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"藥問就問"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"查藥"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"我的藥盒"}</div>
                      <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"提醒設定"}</div>
                      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
                      <div data-name={"Font Size Pill"} style={{height: 26, position: "relative", flexShrink: 0, borderRadius: 999, boxShadow: "inset 0 0 0 1px #D5D4DA", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 10px"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, whiteSpace: "pre"}}>{"字級：大"}</div>
                      </div>
                    </div>
                    <div data-name={"Site Main"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start", padding: "22px 28px 24px 28px"}}>
                      <div data-name={"Proto Title"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start"}}>
                        <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"這顆藥怎麼吃？"}</div>
                        <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"先選症狀，再選藥"}</div>
                      </div>
                      <div data-name={"Search Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                        <div data-name={"Search Field"} style={{flex: "1 1 0", minWidth: 0, height: 42, position: "relative", background: "#F2F1F4", borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 14px"}}>
                          <SearchIcon size={15} style={{width: 15, height: 15, position: "relative", flexShrink: 0, color: "#62616B"}} />
                          <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"輸入藥名"}</div>
                        </div>
                        <div data-name={"Search Button"} style={{height: 42, position: "relative", flexShrink: 0, background: "#2D6A63", borderRadius: 10, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 18px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"搜尋"}</div>
                        </div>
                      </div>
                      <div data-name={"Symptom Chips"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "flex-start"}}>
                        <div data-name={"Symptom Chip"} style={{height: 30, position: "relative", flexShrink: 0, background: "#2D6A63", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"血壓"}</div>
                        </div>
                        <div data-name={"Symptom Chip"} style={{height: 30, position: "relative", flexShrink: 0, background: "#F2F1F4", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"血糖"}</div>
                        </div>
                        <div data-name={"Symptom Chip"} style={{height: 30, position: "relative", flexShrink: 0, background: "#F2F1F4", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"止痛"}</div>
                        </div>
                        <div data-name={"Symptom Chip"} style={{height: 30, position: "relative", flexShrink: 0, background: "#F2F1F4", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"腸胃"}</div>
                        </div>
                        <div data-name={"Symptom Chip"} style={{height: 30, position: "relative", flexShrink: 0, background: "#F2F1F4", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 14px"}}>
                          <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"感冒"}</div>
                        </div>
                      </div>
                      <div data-name={"Med Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
                        <div data-name={"Med Item"} style={{flex: "1 1 0", minWidth: 0, position: "relative", borderRadius: 12, boxShadow: "inset 0 0 0 1px #E0DFE5", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: 12}}>
                          <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#E9E7E0", boxShadow: "inset 0 0 0 1px #D5D4DA", borderRadius: "50%"}} />
                          <div data-name={"Med Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                            <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"脈優"}</div>
                            <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"5 mg・白色圓形"}</div>
                          </div>
                          <ChevronRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#62616B"}} />
                        </div>
                        <div data-name={"Med Item"} style={{flex: "1 1 0", minWidth: 0, position: "relative", borderRadius: 12, boxShadow: "inset 0 0 0 1px #E0DFE5", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: 12}}>
                          <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#F4C2CC", boxShadow: "inset 0 0 0 1px #D5D4DA", borderRadius: "50%"}} />
                          <div data-name={"Med Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                            <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"得安穩"}</div>
                            <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"80 mg・粉紅橢圓"}</div>
                          </div>
                          <ChevronRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#62616B"}} />
                        </div>
                        <div data-name={"Med Item"} style={{flex: "1 1 0", minWidth: 0, position: "relative", borderRadius: 12, boxShadow: "inset 0 0 0 1px #E0DFE5", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: 12}}>
                          <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#EFEDE6", boxShadow: "inset 0 0 0 1px #D5D4DA", borderRadius: "50%"}} />
                          <div data-name={"Med Body"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
                            <div style={{position: "relative", flexShrink: 0, color: "#18171C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"康肯"}</div>
                            <div style={{position: "relative", flexShrink: 0, color: "#62616B", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 500, whiteSpace: "pre"}}>{"1.25 mg・白色心形"}</div>
                          </div>
                          <ChevronRightIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#62616B"}} />
                        </div>
                      </div>
                      <div data-name={"Dose Reminder"} style={{alignSelf: "stretch", height: 38, position: "relative", flexShrink: 0, background: "#DFF0EC", borderRadius: 10, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 14px"}}>
                        <BellIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#2D6A63"}} />
                        <div style={{position: "relative", flexShrink: 0, color: "#2D6A63", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"早餐後 1 顆・每天 1 次"}</div>
                      </div>
                    </div>
                  </div>
                  <div data-name={"Heat Spot 1"} style={{position: "absolute", left: 543, top: 176, width: 72, height: 72, background: "#E28F4040", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Spot Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
                    </div>
                  </div>
                  <div data-name={"Heat Spot 2"} style={{position: "absolute", left: 624, top: 355, width: 60, height: 60, background: "#E28F4040", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Spot Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"2"}</div>
                    </div>
                  </div>
                  <div data-name={"Heat Spot 3"} style={{position: "absolute", left: 115, top: 238, width: 48, height: 48, background: "#E28F4040", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                    <div data-name={"Spot Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
                      <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"3"}</div>
                    </div>
                  </div>
                </div>
                <div data-name={"Page Thumbs"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start", justifyContent: "center"}}>
                  <ChevronLeftIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <div data-name={"Thumb Frame"} style={{width: 84, height: 56, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 2px var(--brand-primary)", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start", padding: 7}}>
                      <div style={{width: 26, height: 5, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 7, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"選藥"}</div>
                  </div>
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <div data-name={"Thumb Frame"} style={{width: 84, height: 56, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start", padding: 7}}>
                      <div style={{width: 26, height: 5, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 7, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"劑量"}</div>
                  </div>
                  <div data-name={"Page Thumb"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "center"}}>
                    <div data-name={"Thumb Frame"} style={{width: 84, height: 56, position: "relative", flexShrink: 0, opacity: 0.6, background: "var(--bg-muted)", borderRadius: 8, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start", padding: 7}}>
                      <div style={{width: 26, height: 5, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 7, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                      <div style={{alignSelf: "stretch", height: 10, position: "relative", flexShrink: 0, background: "#E4E3E9", borderRadius: 2}} />
                    </div>
                    <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"提醒"}</div>
                  </div>
                  <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-tertiary)"}} />
                </div>
              </div>
              <div data-name={"Route Replay"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 10, alignItems: "flex-start", padding: "18px 20px"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"路徑重播・獨居阿姨"}</div>
                <ReplayProgress1 />
                <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"放聲思考：「藥名我不會打…這個放大鏡是要打字嗎？」"}</div>
              </div>
            </div>
            <div data-name={"Test Side"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 20, alignItems: "flex-start"}}>
              <IssueList1 />
              <TestPlan1 />
            </div>
          </div>
        </div>
        <div data-name={"Steward Panel"} style={{width: 380, alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 1px 0 0 0 var(--border-default)", display: "flex", flexDirection: "column", gap: 16, alignItems: "flex-start", padding: 20}}>
          <div data-name={"Messages"} style={{alignSelf: "stretch", flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start"}}>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"原型做好了，3 頁都能點。"}</div>
            <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"我請 6 個 AI 人設照測試任務各走一遍，找到 3 處可能卡住，其中 2 處信心高。這是 AI 觀察，不是真人結果。"}</div>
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
                <div data-name={"直接改介面 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 18px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"不測真人，直接改介面"}</div>
                </div>
                <div data-name={"拿去測 Button"} style={{height: 40, position: "relative", flexShrink: 0, background: "var(--action-primary)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 20px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 800, whiteSpace: "pre"}}>{"拿去給真人測"}</div>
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
