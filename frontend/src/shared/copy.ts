/** 跨模組共用的文案（docs/12_frontend_architecture.md §5.2）。
 *  決策詞兩組分開，不得放進同一個選單（entry-screens-spec §4）。 */
export const COPY = {
  noAccess: "找不到這個專案，或你不是這個專案的成員。",
  backToProjects: "回到專案清單",
  unknownError: "發生未預期的錯誤",
  loadFailed: (reason: string) => `載入失敗：${reason}。`,
  retry: "重試",
  pathLabel: { zero_to_one: "0→1 探索", one_to_hundred: "1→100 改版" } as const,
  decisionWords: {
    zero_to_one: ["推進", "轉向", "補證", "停止"],
    one_to_hundred: ["採用", "調整", "暫緩", "結束"],
  } as const,
};
