/** 失敗原因代碼 → 給使用者看的一句話。到花費上限不在這裡：那是「已暫停」（§2.4）。 */
const TEXT: Record<string, string> = {
  rate_limit: "模型忙線中，稍後再試", unavailable: "模型暫時連不上", model_unavailable: "模型暫時連不上", timeout: "等太久沒有回應",
  validation: "AI 回傳的內容格式不對", model_output_invalid: "AI 回傳的內容格式不對", model_refused: "模型拒絕了這個請求", refused: "AI 拒絕處理這段內容，所以停在這裡，沒有採用任何結果。",
  no_sources: "找不到可以引用的使用者意見，換個說明再試", llm: "AI 這一步沒有做完，稍後再試",
  quota: "模型額度用完了", model_quota_exceeded: "模型額度用完了", billing: "模型帳號的付款設定有問題", interrupted: "服務中斷過，工作沒有跑完",
};
export const knownReason = (code: string | null | undefined) => (code ? TEXT[code] : undefined);
export const reasonText = (code: string | null | undefined) => (code && TEXT[code]) || "發生錯誤";
