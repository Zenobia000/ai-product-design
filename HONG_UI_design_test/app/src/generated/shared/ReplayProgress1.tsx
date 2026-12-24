import { Play as PlayIcon } from 'lucide-react'

export default function ReplayProgress1() {
  return (
    <div data-name={"Replay Progress"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "center"}}>
      <div data-name={"Play Button"} style={{width: 28, height: 28, position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <PlayIcon size={12} style={{width: 12, height: 12, position: "relative", flexShrink: 0, color: "var(--text-primary)"}} />
      </div>
      <div data-name={"Replay Track"} style={{flex: "1 1 0", minWidth: 0, height: 6, position: "relative", background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start"}}>
        <div style={{width: 132, height: 6, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 999}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"0:42 / 1:16"}</div>
    </div>
  )
}
