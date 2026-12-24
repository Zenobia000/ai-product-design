import { Check as CheckIcon } from 'lucide-react'

export default function StageRail4() {
  return (
    <div data-name={"Stage Rail"} style={{flex: "1 1 0", minWidth: 0, position: "relative", display: "flex", flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center"}}>
      <div data-name={"Done Dot"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"需求"}</div>
      <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#85848E"}} />
      <div data-name={"Done Dot"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"研究"}</div>
      <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#85848E"}} />
      <div data-name={"Done Dot"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"設計"}</div>
      <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "#85848E"}} />
      <div data-name={"Done Dot"} style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "#85848E", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <CheckIcon size={11} style={{width: 11, height: 11, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, whiteSpace: "pre"}}>{"開發"}</div>
      <div style={{width: 28, height: 2, position: "relative", flexShrink: 0, background: "linear-gradient(90deg, #85848E 0%, #E28F40 100%)"}} />
      <div data-name={"Current Station"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "0px 4px"}}>
        <div style={{width: 18, height: 18, position: "relative", flexShrink: 0, background: "var(--brand-primary)", boxShadow: "0 0 0 4px #E28F4040", borderRadius: "50%"}} />
      </div>
      <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 800, whiteSpace: "pre"}}>{"測試"}</div>
    </div>
  )
}
