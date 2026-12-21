/** S1、S2 文案（docs/design/entry-screens-spec.md §5）。 */
export const PROJECT_COPY = {
  listTitle: "專案",
  create: "建立專案",
  empty: "還沒有專案。從一個構想或一個原型開始。",
  loading: "專案清單載入中",
  openPlan: "測試計畫",
  openEvidence: "證據判定",
  dialogTitle: "建立專案",
  name: "專案名稱",
  pathQuestion: "這個專案目前有原型嗎？",
  pathZero: "尚無原型：從構想或問題開始探索（0→1）",
  pathHundred: "已有原型：以真人測試持續改版（1→100）",
  submit: "建立",
  submitting: "建立中…",
  cancel: "取消",
  createFailed: (reason: string) => `建立失敗：${reason}。你輸入的內容仍在畫面上，請重試。`,
  zeroToOneNotYet: "0→1 研究設定畫面尚未實作（KICK-1），專案已建立。",
};
