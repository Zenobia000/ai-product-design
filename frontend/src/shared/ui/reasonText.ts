/** 失敗原因代碼 → 給使用者看的一句話。內測與改版碰到花費上限另外顯示「已暫停」（§2.4）。
 * 後端新增種類要一起加在這裡，reasonText.test.ts 會檢查。 */
const TEXT: Record<string, string> = {
  rate_limit: "模型忙線中，稍後再試", unavailable: "模型暫時連不上", model_unavailable: "模型暫時連不上", timeout: "等太久沒有回應",
  validation: "AI 回傳的內容格式不對", model_output_invalid: "AI 回傳的內容格式不對", model_refused: "模型拒絕了這個請求", refused: "AI 拒絕處理這段內容，所以停在這裡，沒有採用任何結果。",
  no_sources: "找不到可以引用的使用者意見，換個說明再試", llm: "AI 這次的回覆沒辦法採用，請再試一次", connection: "連不上 AI 服務，請確認網路，或稍後再試",
  quota: "模型額度用完了", model_quota_exceeded: "模型額度用完了", billing: "AI 帳戶的付款設定有問題，要先到 Anthropic Console 處理，再試才有用", interrupted: "服務中斷過，工作沒有跑完",
  budget: "這個專案的花費到上限了", budget_unknown: "讀不到或寫不進花費紀錄，為了不超支先停下；請檢查磁碟空間與資料庫",
  spend_limit: "AI 帳戶的花費上限到了，要先到 Anthropic Console 調整，重試才有用",
  price_unknown: "查不到 AI 型號的單價，算不出花費，所以沒有送出；請先檢查型號設定",
  model_setting: "AI 型號設定有誤，請先檢查設定", auth: "AI 服務的金鑰或帳號有問題，要先改好設定，再試才有用", context: "內容太長，超過 AI 一次能讀的量", truncated: "AI 的回答太長被截斷，沒有採用", exception: "這一步程式出錯",
};
export const knownReason = (code: string | null | undefined) => (code ? TEXT[code] : undefined);
export const reasonText = (code: string | null | undefined) => (code && TEXT[code]) || "發生錯誤";
