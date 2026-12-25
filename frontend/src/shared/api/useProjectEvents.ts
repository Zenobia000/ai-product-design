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

/** 整個專案只開一條 SSE（由 ProjectShell 呼叫）。斷線由 EventSource 帶 Last-Event-ID 續接。
 *  畫面狀態以 GET 為準：收到事件就讓 queryKey 以 ["project", pid] 開頭的查詢重新讀取。
 *  run_progress 最多每 2 秒一筆，只重讀那一輪。 */
export function useProjectEvents(pid: string | undefined): "live" | "reconnecting" {
  const client = useQueryClient();
  const [connection, setConnection] = useState<"live" | "reconnecting">("live");
  useEffect(() => {
    if (!pid || typeof EventSource === "undefined" || import.meta.env.VITE_API_MOCK === "1") return;
    let source: EventSource | undefined;
    let closed = false;
    const refresh = () => void client.invalidateQueries({ queryKey: projectKey(pid) });
    // 先拿目前的事件序號再連，避免從第一筆重播；拿不到就照常連。
    void api<Flow>(`/projects/${pid}/flow`).then((flow) => flow.last_event_id, () => undefined).then((last) => {
      if (closed) return;
      source = new EventSource(`/api/projects/${pid}/events${last === undefined ? "" : `?last_event_id=${last}`}`);
      source.onopen = () => {
        setConnection("live");
        refresh();
      };
      source.onerror = () => setConnection("reconnecting");
      const progress = (event: Event) => {
        const id = runId((event as MessageEvent).data);
        if (id) void client.invalidateQueries({ queryKey: [...projectKey(pid), "run", id] });
        else refresh();
      };
      for (const type of PROJECT_EVENTS) source.addEventListener(type, type === "run_progress" ? progress : refresh);
    });
    return () => {
      closed = true;
      source?.close();
    };
  }, [pid, client]);
  return connection;
}
