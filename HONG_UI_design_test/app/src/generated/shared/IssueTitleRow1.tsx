

export default function IssueTitleRow1() {
  return (
    <div data-name={"Issue Title Row"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "flex-start"}}>
      <div data-name={"Issue Number"} style={{width: 24, height: 24, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Manrope', sans-serif", fontSize: 12, fontWeight: 800, whiteSpace: "pre"}}>{"1"}</div>
      </div>
      <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, lineHeight: 1.45, whiteSpace: "pre-wrap"}}>{"搜尋框只認完整藥名，打別名找不到"}</div>
      <div data-name={"Confidence Tag"} style={{position: "relative", flexShrink: 0, background: "#FCEBD9", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"信心 高"}</div>
      </div>
    </div>
  )
}
