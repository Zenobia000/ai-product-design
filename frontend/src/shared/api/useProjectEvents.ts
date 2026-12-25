import { useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { api } from "./client";
import { projectKey } from "./queries";
import type { Flow } from "./types";

/** 0→1 後端既有的事件＋契約 §2 新增的四種。 */
export const PROJECT_EVENTS = [
  "status", "waiting", "artifact", "artifact_stale", "checkpoint_created", "checkpoint_decided", "checkpoint_reopened",
  "agent_started", "agent_progress", "agent_finished", "agent_failed", "agent_output_rejected", "budget_warning", "budget_exceeded", "delivered", "error",
  "testing_updated", "run_progress", "run_paused", "run_finished", "iteration_updated",
] as const;

const runId = (data: unknown): string | undefined => {
  try {
    const id = (JSON.parse(String(data)) as { run_id?: unknown }).run_id;
    return typeof id === "string" ? id : undefined;
  } catch {
    return undefined;
  }
};

/** 連線被關掉後多久重開一次。 */
export const RECONNECT_MS = 3000;

/** 整個專案只開一條 SSE（由 ProjectShell 呼叫）。網路中斷由 EventSource 帶 Last-Event-ID 自己續接；
 *  後端停機時代理回錯誤狀態碼，EventSource 會永久關閉，這裡隔幾秒重開。每次接上都重讀專案。
 *  畫面狀態以 GET 為準：收到事件就讓 queryKey 以 ["project", pid] 開頭的查詢重新讀取。
 *  run_progress 最多每 2 秒一筆，只重讀那一輪。 */
export function useProjectEvents(pid: string | undefined): "live" | "reconnecting" {
  const client = useQueryClient();
  const [connection, setConnection] = useState<"live" | "reconnecting">("live");
  useEffect(() => {
    if (!pid || typeof EventSource === "undefined" || import.meta.env.VITE_API_MOCK === "1") return;
    let source: EventSource | undefined;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let closed = false;
    const refresh = () => void client.invalidateQueries({ queryKey: projectKey(pid) });
    const progress = (event: Event) => {
      const id = runId((event as MessageEvent).data);
      if (id) void client.invalidateQueries({ queryKey: [...projectKey(pid), "run", id] });
      else refresh();
    };
    const open = (last: number | undefined) => {
      if (closed) return;
      const current = new EventSource(`/api/projects/${pid}/events${last === undefined ? "" : `?last_event_id=${last}`}`);
      source = current;
      current.onopen = () => {
        setConnection("live");
        refresh();
      };
      current.onerror = () => {
        setConnection("reconnecting");
        if (current.readyState !== 2) return; // 2＝CLOSED：瀏覽器不會再試
        current.close();
        later();
      };
      for (const type of PROJECT_EVENTS) current.addEventListener(type, type === "run_progress" ? progress : refresh);
    };
    // 先拿目前的事件序號再連，避免從第一筆重播。
    const lastEventId = () => api<Flow>(`/projects/${pid}/flow`).then((flow) => flow.last_event_id);
    const later = () => {
      if (closed) return;
      clearTimeout(timer);
      timer = setTimeout(() => void lastEventId().then(open, later), RECONNECT_MS); // 後端還沒回來就再等
    };
    void lastEventId().then(open, () => open(undefined)); // 第一次拿不到就照常連
    return () => {
      closed = true;
      clearTimeout(timer);
      source?.close();
    };
  }, [pid, client]);
  return connection;
}
