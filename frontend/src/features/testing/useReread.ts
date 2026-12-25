import { useQueryClient } from "@tanstack/react-query";
import { useEffect } from "react";
import { projectKey } from "../../shared/api/queries";

const REREAD_MS = 5000;

/** 事件不是唯一的依據：後端重啟後連線可能看起來正常卻收不到任何東西，有工作在跑的時候定時重讀整個專案。 */
export function useReread(pid: string, busy: boolean) {
  const client = useQueryClient();
  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(() => void client.invalidateQueries({ queryKey: projectKey(pid) }), REREAD_MS);
    return () => clearInterval(timer);
  }, [busy, client, pid]);
}
