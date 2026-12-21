/** 跨模組共用的文案（docs/12_frontend_architecture.md §5.2）。
 *  決策詞兩組分開，不得放進同一個選單（entry-screens-spec §4）。 */
export const COPY = {
  noAccess: "找不到這個專案，或你不是這個專案的成員。",
  backToProjects: "回到專案清單",
  unknownError: "發生未預期的錯誤",
  loadFailed: (reason: string) => `載入失敗：${reason}。`,
  retry: "重試",
  wrongPath: (name: string, path: "zero_to_one" | "one_to_hundred") =>
    path === "zero_to_one"
      ? `「${name}」是 0→1 專案，沒有測試計畫與改版方案；0→1 的研究設定畫面尚未實作（KICK-1）。`
      : `「${name}」是 1→100 專案，沒有 0→1 的畫面。`,
  /** 套用 AI 建議後的版本標示（ADR-010 U3）：AI 建議、確認的人 */
  aiEdited: (who: string) => `◇ AI 建議、${who} 確認`,
  pathLabel: { zero_to_one: "0→1 探索", one_to_hundred: "1→100 改版" } as const,
  /** TRIA 判定詞：對單一問題的證據判定，不是路徑決策（tria-prec-screens-spec §5） */
  verdict: { supported: "支持", refuted: "反駁", insufficient: "證據不足", none: "待判定" } as const,
  /** 來源標籤：文字＋符號，不只靠顏色（tria-prec-screens-spec §2 D1） */
  source: {
    ai: "◇ AI 觀察・不是證據",
    human: "● 真人證據",
    humanFound: "真人發現",
    aiPrecheck: "AI 預檢",
  },
  approval: { pending_approval: "待 PM 核可", approved: "已核可・待複測", rejected: "已退回" } as const,
  decisionWords: {
    zero_to_one: ["推進", "轉向", "補證", "停止"],
    one_to_hundred: ["採用", "調整", "暫緩", "結束"],
  } as const,
};
