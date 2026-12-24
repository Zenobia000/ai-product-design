

export default function PlanField1() {
  return (
    <div data-name={"Plan Field"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 3, alignItems: "flex-start"}}>
      <div data-name={"Plan Label"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "center"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"成功條件"}</div>
        <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
        </div>
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 600, whiteSpace: "pre"}}>{"3 步內完成"}</div>
    </div>
  )
}
