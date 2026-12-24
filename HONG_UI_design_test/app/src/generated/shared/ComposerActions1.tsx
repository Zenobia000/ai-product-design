import { Mic as MicIcon, Plus as PlusIcon } from 'lucide-react'

export default function ComposerActions1() {
  return (
    <div data-name={"Composer Actions"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 14, alignItems: "center"}}>
      <div data-name={"Attach Button"} style={{width: 44, height: 44, position: "relative", flexShrink: 0, background: "#FFFAF3", borderRadius: 999, boxShadow: "inset 0 0 0 1px #2B1D1224", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <PlusIcon size={20} style={{width: 20, height: 20, position: "relative", flexShrink: 0, color: "var(--start-text)"}} />
      </div>
      <div style={{flex: "1 1 0", minWidth: 0, height: 1, position: "relative", display: "flex", flexDirection: "row", alignItems: "flex-start"}} />
      <div style={{position: "relative", flexShrink: 0, color: "var(--start-text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 600, whiteSpace: "pre"}}>{"按一下開始說"}</div>
      <div data-name={"Mic Button Hero"} style={{width: 64, height: 64, position: "relative", flexShrink: 0, background: "linear-gradient(160deg, #EE6A1A 0%, #D4500C 100%)", borderRadius: 999, boxShadow: "0px 10px 24px 0px #EA611399, 0 0 0 7px #F88F2229", display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
        <MicIcon size={26} style={{width: 26, height: 26, position: "relative", flexShrink: 0, color: "#FFFFFF"}} />
      </div>
    </div>
  )
}
