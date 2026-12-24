import StageRail1 from './StageRail1'

export default function TopBar1() {
  return (
    <div data-name={"Top Bar"} style={{alignSelf: "stretch", height: 65, position: "relative", flexShrink: 0, background: "var(--bg-surface)", boxShadow: "inset 0 -1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", alignItems: "center", padding: "0px 24px"}}>
      <div data-name={"Logo"} style={{width: 260, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
        <div data-name={"Logo Mark"} style={{width: 28, height: 28, position: "relative", flexShrink: 0}}>
          <svg style={{position: "absolute", left: 5, top: 6, width: 18, height: 18}} viewBox="0 0 18 18" overflow="visible"><path d="M 18.00 9.00 A 9.0 9.0 0 0 0 0.00 9.00 L 9.0 9.0 Z" fill="var(--brand-primary)" /></svg>
          <div style={{position: "absolute", left: 1, top: 15, width: 26, height: 2, background: "var(--text-primary)", borderRadius: 1}} />
        </div>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Manrope', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"ProdVigator"}</div>
      </div>
      <StageRail1 />
      <div data-name={"Meta"} style={{width: 260, position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "center", justifyContent: "flex-end"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"已儲存"}</div>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"版本紀錄"}</div>
      </div>
    </div>
  )
}
