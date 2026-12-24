import IssueCard1 from './IssueCard1'
import IssueCard2 from './IssueCard2'
import IssueCard3 from './IssueCard3'

export default function IssueList1() {
  return (
    <div data-name={"Issue List"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 12, alignItems: "flex-start", padding: 18}}>
      <div data-name={"Issue Head"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 16, fontWeight: 800, whiteSpace: "pre"}}>{"內測問題清單（3）"}</div>
        <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
        <div data-name={"全部轉成觀察表 Button"} style={{height: 36, position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 999, boxShadow: "inset 0 0 0 1px var(--border-strong)", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", padding: "0px 14px"}}>
          <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 700, whiteSpace: "pre"}}>{"全部轉成觀察表"}</div>
        </div>
      </div>
      <IssueCard1 />
      <IssueCard2 />
      <IssueCard3 />
    </div>
  )
}
