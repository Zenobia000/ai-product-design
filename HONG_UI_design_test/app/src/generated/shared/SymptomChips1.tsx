

export default function SymptomChips1() {
  return (
    <div data-name={"Symptom Chips"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 6, alignItems: "flex-start"}}>
      <div data-name={"Symptom"} style={{height: 32, position: "relative", flexShrink: 0, background: "#2F6F6A", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"血壓"}</div>
      </div>
      <div data-name={"Symptom"} style={{height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"血糖"}</div>
      </div>
      <div data-name={"Symptom"} style={{height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"止痛"}</div>
      </div>
      <div data-name={"Symptom"} style={{height: 32, position: "relative", flexShrink: 0, background: "var(--bg-well)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 12px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"腸胃"}</div>
      </div>
    </div>
  )
}
