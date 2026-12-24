import IssueTitleRow3 from './IssueTitleRow3'

export default function IssueCard3() {
  return (
    <div data-name={"Issue Card"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 16, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start", padding: 14}}>
      <IssueTitleRow3 />
      <div data-name={"Issue Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 34px"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"選藥頁・步驟 1・v1.0・1/6 人設"}</div>
      </div>
      <div data-name={"Issue Note"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 0px 0px 34px"}}>
        <div style={{flex: "1 1 0", minWidth: 0, position: "relative", color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 600, lineHeight: 1.5, whiteSpace: "pre-wrap"}}>{"低信心：只排進真人觀察表，不直接進報告"}</div>
      </div>
    </div>
  )
}
