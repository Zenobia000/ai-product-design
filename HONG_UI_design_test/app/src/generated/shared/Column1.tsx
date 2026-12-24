

export default function Column1() {
  return (
    <div data-name={"還沒驗證 Column"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-start"}}>
      <div data-name={"Label Row"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"還沒驗證"}</div>
        <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
        </div>
      </div>
      <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"65 歲以上只跑過 AI 預檢，還沒有真人結果。"}</div>
    </div>
  )
}
