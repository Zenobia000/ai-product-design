import { BatteryFull as BatteryFullIcon, Bell as BellIcon, Search as SearchIcon, Signal as SignalIcon } from 'lucide-react'
import MedItem1 from './MedItem1'
import MedItem2 from './MedItem2'
import MedItem3 from './MedItem3'
import SymptomChips1 from './SymptomChips1'

export default function Phone1() {
  return (
    <div data-name={"Phone"} style={{width: 264, height: 524, position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 36, boxShadow: "0 0 0 6px #29262F", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: "18px 16px 16px 16px"}}>
      <div data-name={"Status Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"9:41"}</div>
        <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
        <SignalIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
        <BatteryFullIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
      </div>
      <div data-name={"Proto Title"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 2, alignItems: "flex-start", padding: "6px 0px 0px 0px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 20, fontWeight: 800, whiteSpace: "pre"}}>{"這顆藥怎麼吃？"}</div>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"先選症狀，再選藥"}</div>
      </div>
      <div data-name={"Search Field"} style={{alignSelf: "stretch", height: 44, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "0px 10px 0px 12px"}}>
        <SearchIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"輸入藥名"}</div>
        <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
      </div>
      <SymptomChips1 />
      <MedItem1 />
      <MedItem2 />
      <MedItem3 />
      <div style={{width: 1, flex: "1 1 0", minHeight: 0, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
      <div data-name={"Dose Reminder"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#E3F1EF", borderRadius: 12, display: "flex", flexDirection: "row", gap: 8, alignItems: "center", padding: "10px 10px 10px 12px"}}>
        <BellIcon size={14} style={{width: 14, height: 14, position: "relative", flexShrink: 0, color: "#2F6F6A"}} />
        <div style={{position: "relative", flexShrink: 0, color: "#2F6F6A", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"早餐後 1 顆・每天 1 次"}</div>
        <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
      </div>
    </div>
  )
}
