import { useState } from "react";
import { Button } from "../../../shared/ui/Button";
import s from "./ReportPage.module.css";

/** 伺服器給的中文檔名在 filename*；讀不到時用英數的退路名稱。 */
function fileName(header: string | null): string {
  const encoded = header?.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
  return encoded ? decodeURIComponent(encoded) : "ai-test-report.html";
}

async function save(url: string) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(String(response.status));
  const href = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = href;
  link.download = fileName(response.headers.get("Content-Disposition"));
  link.click();
  setTimeout(() => URL.revokeObjectURL(href), 10_000);
}

export function DownloadReport({ pid, runId, analysing }: { pid: string; runId: string; analysing: boolean }) {
  const [state, setState] = useState<"idle" | "busy" | "failed">("idle");
  const start = () => {
    setState("busy");
    save(`/api/projects/${pid}/testing/runs/${runId}/report.html`).then(() => setState("idle"), () => setState("failed"));
  };
  return (
    <div className={s.download}>
      <Button small busy={state === "busy"} blockedReason={analysing} onClick={start}>下載報告</Button>
      <span className={s.meta}>{analysing ? "問題整理完才能下載" : "分享前請先看過截圖，裡面可能有個人資料或內部內容"}</span>
      <span role="status" className={state === "failed" ? s.failed : s.meta}>{state === "busy" ? "正在產生報告…" : state === "failed" ? "下載失敗，請再按一次" : ""}</span>
    </div>
  );
}
