import IssueTitleRow2 from './IssueTitleRow2'

export default function IssueCard2() {
  return (
    <div data-name={"Issue Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
      <IssueTitleRow2 />
      <div data-name={"Issue Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 34px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"選藥頁・步驟 2・v1.0・4/6 人設"}</div>
      </div>
    </div>
  )
}
