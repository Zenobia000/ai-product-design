import { ChevronRight as ChevronRightIcon } from 'lucide-react'

export default function MedItem3() {
  return (
    <div data-name={"Med Item"} style={{alignSelf: "stretch", height: 56, position: "relative", flexShrink: 0, borderRadius: 14, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 12px"}}>
      <div style={{width: 22, height: 22, position: "relative", flexShrink: 0, background: "#F1EFEA", boxShadow: "inset 0 0 0 1px #18171C29", borderRadius: "50%"}} />
      <div data-name={"Med Info"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 1, alignItems: "flex-start"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"康肯"}</div>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"1.25 mg・白色心形"}</div>
      </div>
      <ChevronRightIcon size={16} style={{width: 16, height: 16, position: "relative", flexShrink: 0, color: "var(--text-muted)"}} />
    </div>
  )
}
