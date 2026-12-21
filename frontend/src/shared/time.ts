/** 時間顯示：台灣時區、24 小時制。 */
export function formatTime(iso: string): string {
  return new Date(iso).toLocaleString("zh-TW", { hour12: false, timeZone: "Asia/Taipei" });
}
