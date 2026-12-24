import ComposerActions1 from '../shared/ComposerActions1'

export default function Screen01() {
  return (
    <div data-name={"說出想法"} style={{width: 1440, height: 900, position: "relative", flexShrink: 0, background: "linear-gradient(180deg, #FFFDF9 0%, #FFF7EC 58.0%, #FFE9CF 100%)", display: "flex", flexDirection: "column", alignItems: "center", overflow: "hidden"}}>
      <div style={{position: "absolute", left: -40, top: 470, width: 1520, height: 700, background: "radial-gradient(ellipse 50% 50% at 50.0% 50.0%, #F88F226B 0%, #FBB93133 45.0%, #FFE3B300 90.0%)", borderRadius: "50%"}} />
      <div style={{position: "absolute", left: 604, top: 694, width: 232, height: 232, background: "radial-gradient(ellipse 75.0% 75.0% at 50.0% 28.000000000000004%, #FFDD7A 0%, #FBB931 34.0%, #F88F22 68.0%, #EA6113 100%)", boxShadow: "0px 0px 80px 0px #F88F228C", borderRadius: "50%"}} />
      <div style={{position: "absolute", left: -700, top: 806, width: 2840, height: 560, background: "linear-gradient(180deg, #FFF9F0 0%, #FFEFDB 30.0%)", borderRadius: "50%"}} />
      <div data-name={"Start Top Bar"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", alignItems: "center", justifyContent: "space-between", padding: "24px 40px"}}>
        <div data-name={"Logo"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 10, alignItems: "center"}}>
          <div data-name={"Logo Mark"} style={{width: 28, height: 28, position: "relative", flexShrink: 0}}>
            <svg style={{position: "absolute", left: 5, top: 6, width: 18, height: 18}} viewBox="0 0 18 18" overflow="visible"><path d="M 18.00 9.00 A 9.0 9.0 0 0 0 0.00 9.00 L 9.0 9.0 Z" fill="#EA6113" /></svg>
            <div style={{position: "absolute", left: 1, top: 15, width: 26, height: 2, background: "var(--start-text)", borderRadius: 1}} />
          </div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--start-text)", fontFamily: "'Manrope', sans-serif", fontSize: 17, fontWeight: 800, whiteSpace: "pre"}}>{"ProdVigator"}</div>
        </div>
        <div data-name={"Continue Pill"} style={{height: 44, position: "relative", flexShrink: 0, background: "#FFFFFFBF", borderRadius: 999, boxShadow: "inset 0 0 0 1px #2B1D121F", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 18px"}}>
          <div style={{width: 8, height: 8, position: "relative", flexShrink: 0, background: "#EA6113", boxShadow: "0 0 0 3px #EA611333", borderRadius: "50%"}} />
          <div style={{position: "relative", flexShrink: 0, color: "var(--start-text)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 14, fontWeight: 700, whiteSpace: "pre"}}>{"繼續「藥問就問」"}</div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--start-text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 13, fontWeight: 500, whiteSpace: "pre"}}>{"等你選方案"}</div>
        </div>
      </div>
      <div data-name={"Start Stage"} style={{width: 760, position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 28, alignItems: "center", padding: "72px 0px 0px 0px"}}>
        <div data-name={"Heading Group"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "column", gap: 14, alignItems: "center"}}>
          <div style={{position: "relative", flexShrink: 0, color: "var(--start-text)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 44, fontWeight: 800, letterSpacing: -0.88, lineHeight: 1.2, whiteSpace: "pre"}}>{"想讓哪個點子接受現實的考驗？"}</div>
          <div style={{position: "relative", flexShrink: 0, color: "var(--start-text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 500, whiteSpace: "pre"}}>{"想法再亂、痛點再無解都可以丟進來，為你指點迷津是我的工作。"}</div>
        </div>
        <div data-name={"Composer Hero"} style={{alignSelf: "stretch", position: "relative", flexShrink: 0, background: "#FFFFFF", borderRadius: 28, boxShadow: "0px 24px 60px 0px #EA61134D, 0px 2px 6px 0px #2B1D120A", display: "flex", flexDirection: "column", gap: 44, alignItems: "flex-start", padding: "24px 24px 20px 26px"}}>
          <div style={{position: "relative", flexShrink: 0, color: "#7A6A5C", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 18, fontWeight: 500, whiteSpace: "pre"}}>{"文件、錄音檔、圖片、網址，有什麼丟什麼"}</div>
          <ComposerActions1 />
        </div>
        <div data-name={"Entry Chips"} style={{position: "relative", flexShrink: 0, display: "flex", flexDirection: "row", gap: 16, alignItems: "flex-start"}}>
          <div data-name={"Entry 0→1"} style={{height: 52, position: "relative", flexShrink: 0, background: "#FFFFFFCC", borderRadius: 999, boxShadow: "inset 0 0 0 1px #2B1D121F", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 22px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"0→1"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-text)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"找方向"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, whiteSpace: "pre"}}>{"我有一個想法"}</div>
          </div>
          <div data-name={"Entry 1→100"} style={{height: 52, position: "relative", flexShrink: 0, background: "#FFFFFFCC", borderRadius: 999, boxShadow: "inset 0 0 0 1px #2B1D121F", display: "flex", flexDirection: "row", gap: 10, alignItems: "center", padding: "0px 22px"}}>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-brand)", fontFamily: "'Manrope', sans-serif", fontSize: 15, fontWeight: 800, whiteSpace: "pre"}}>{"1→100"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-text)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 700, whiteSpace: "pre"}}>{"做測試"}</div>
            <div style={{position: "relative", flexShrink: 0, color: "var(--start-text-secondary)", fontFamily: "'Noto Sans TC', sans-serif", fontSize: 15, fontWeight: 500, whiteSpace: "pre"}}>{"我已經有原型或產品"}</div>
          </div>
        </div>
      </div>
    </div>
  )
}
