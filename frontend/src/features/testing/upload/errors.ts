/** 上傳的錯誤碼裡，後端訊息不足以讓使用者知道下一步的那幾個。其他沿用後端訊息。 */
const UPLOAD_ERROR: Record<string, string> = {
  storage_full: "伺服器的儲存空間滿了，檔案沒有上傳。請通知管理者清出空間後再試。",
  length_required: "檔案沒有完整送出，請重新選擇檔案再上傳一次。",
  upload_busy: "現在有其他檔案正在處理，請稍後再按一次。",
};
export const uploadMessage = (error: { code?: string | undefined; message: string }) => UPLOAD_ERROR[error.code ?? ""] ?? error.message;
