import SectionHead1 from '../shared/SectionHead1'

export default function Screen42() {
  return (
    <div data-name={"方案 A・一句話拆解"} style={{width: 828, position: "relative", flexShrink: 0, background: "var(--bg-page)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: 28, overflow: "hidden"}}>
      <div data-name={"Option Heading"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
        <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 24, fontWeight: 800, whiteSpace: "pre"}}>{"方案 A・一句話拆解"}</div>
        <div style={{alignSelf: "stretch", position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 500, lineHeight: 1.6, whiteSpace: "pre-wrap"}}>{"把一句話概念本身當成檢核表：每一段話底下標出它是 5W1H 的哪一項、有什麼證據。"}</div>
      </div>
      <div data-name={"Section 1"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "var(--bg-surface)", borderRadius: 24, boxShadow: "inset 0 0 0 1px var(--border-card)", display: "flex", flexDirection: "column", gap: 18, alignItems: "flex-start", padding: "22px 24px"}}>
        <SectionHead1 />
        <div data-name={"Sentence Canvas"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 20, alignItems: "flex-start", padding: "4px 0px"}}>
          <div data-name={"Sentence Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"自己管藥的長輩"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"Who"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"誰"}</div>
                <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 5 位"}</div>
                </div>
              </div>
            </div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 500, whiteSpace: "pre"}}>{"，"}</div>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"拿藥回家要吃的那一刻"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"When"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"何時"}</div>
                <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 4 位"}</div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Sentence Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 500, whiteSpace: "pre"}}>{"在"}</div>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"家裡，身邊沒人可問"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"Where"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"在哪"}</div>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"社群 81 則"}</div>
                </div>
              </div>
            </div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 500, whiteSpace: "pre"}}>{"卡在"}</div>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"分不出哪顆是哪顆"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"What"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"卡在哪"}</div>
                <div data-name={"Status Tag"} style={{position: "relative", flexShrink: 0, background: "var(--bg-muted)", borderRadius: 999, display: "flex", flexDirection: "row", gap: 4, alignItems: "center", padding: "2px 8px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"社群 128 則"}</div>
                </div>
              </div>
            </div>
          </div>
          <div data-name={"Sentence Line"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 12, alignItems: "flex-start"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 500, whiteSpace: "pre"}}>{"因為"}</div>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"藥名是英文、吃法是縮寫"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"Why"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"為什麼"}</div>
                <div data-name={"Human Chip"} style={{position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 999, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "#FFFFFF", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"真人 3 位"}</div>
                </div>
              </div>
            </div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-tertiary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 500, whiteSpace: "pre"}}>{"所以"}</div>
            <div data-name={"Sentence Chunk"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 6, alignItems: "flex-start"}}>
              <div style={{position: "relative", flexShrink: 0, color: "var(--text-primary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 22, fontWeight: 800, whiteSpace: "pre"}}>{"拍藥袋看大字吃法"}</div>
              <div style={{alignSelf: "stretch", height: 3, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 2}} />
              <div data-name={"Chunk Meta"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Manrope', sans-serif", fontSize: 11, fontWeight: 800, whiteSpace: "pre"}}>{"How"}</div>
                <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 11, fontWeight: 600, whiteSpace: "pre"}}>{"怎麼解"}</div>
                <div data-name={"Inferred Chip"} style={{position: "relative", flexShrink: 0, borderRadius: 999, outline: "1.5px dashed var(--brand-primary)", outlineOffset: -1.5, display: "flex", flexDirection: "row", alignItems: "flex-start", padding: "3px 9px"}}>
                  <div style={{position: "relative", flexShrink: 0, color: "var(--text-brand)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 700, whiteSpace: "pre"}}>{"AI 推測"}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div data-name={"Underline Legend"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, boxShadow: "inset 0 1px 0 0 var(--border-default)", display: "flex", flexDirection: "row", gap: 16, alignItems: "center", padding: "12px 0px 0px 0px"}}>
          <div data-name={"Legend Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
            <div style={{width: 24, height: 3, position: "relative", flexShrink: 0, background: "var(--evidence-human)", borderRadius: 2}} />
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"有真人或社群證據"}</div>
          </div>
          <div data-name={"Legend Item"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 8, alignItems: "center"}}>
            <div style={{width: 24, height: 3, position: "relative", flexShrink: 0, background: "var(--brand-primary)", borderRadius: 2}} />
            <div style={{position: "relative", flexShrink: 0, color: "var(--text-muted)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 12, fontWeight: 500, whiteSpace: "pre"}}>{"AI 推測，還沒驗證"}</div>
          </div>
        </div>
      </div>
    </div>
  )
}
