/** 建立層冪等鍵（docs/12_frontend_architecture.md §3.3）：
 *  表單開啟時產生、存在表單狀態裡；重試與重複點擊沿用同一把；送出成功後呼叫 renew() 丟棄。 */
import { useCallback, useState } from "react";
import { newIdempotencyKey } from "../api/client";

export function useIdempotencyKey(): [string, () => void] {
  const [key, setKey] = useState(newIdempotencyKey);
  const renew = useCallback(() => setKey(newIdempotencyKey()), []);
  return [key, renew];
}
