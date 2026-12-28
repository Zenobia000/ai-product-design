/** 上傳逐字稿與記錄訪談的彈窗。移植自 next/EvidenceStep.tsx、InterviewStep.tsx。 */
import { useState } from "react";
import { Button } from "../../../shared/ui/Button";
import { Dialog } from "../../../shared/ui/Dialog";
import { TextArea, TextField } from "../../../shared/ui/Field";
import { Notice } from "../../../shared/ui/Notice";
import { Skeleton } from "../../../shared/ui/States";
import { useEvidenceActions, useInterview } from "./evidence";

const CLOUD_NOTE = "內容會送到雲端 AI 整理。這個版本只能用虛構資料，請勿輸入真實個資。";

export function UploadDialog({ pid, onClose, onSaved }: { pid: string; onClose(): void; onSaved(started: boolean): void }) {
  const { upload } = useEvidenceActions(pid);
  const [file, setFile] = useState<File | null>(null);
  const [scope, setScope] = useState("");
  const [reviewer, setReviewer] = useState("");
  const [label, setLabel] = useState("");
  const [tried, setTried] = useState(false);
  const fileError = !file ? "請選一個逐字稿檔" : file.size > 1024 * 1024 ? "檔案太大了：最多 1 MB" : "";

  function submit() {
    setTried(true);
    if (fileError || !scope.trim()) return;
    upload.mutate({ file: file!, consent_scope: scope.trim(), reviewer: reviewer.trim(), respondent_label: label.trim() }, { onSuccess: onSaved });
  }

  return (
    <Dialog title="上傳逐字稿" busy={upload.isPending} dirty={Boolean(file || scope)} onClose={onClose} onSubmit={submit}
      footer={<><Button busy={upload.isPending} onClick={onClose}>取消</Button><Button variant="primary" type="submit" busy={upload.isPending}>{upload.isPending ? "上傳中" : "上傳"}</Button></>}>
      <TextField label="逐字稿檔" hint="txt、md、csv，1 MB 以內" type="file" accept=".txt,.md,.csv" error={tried ? fileError : null}
        onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
      <TextField label="同意範圍（必填）" hint="例：專案內部與交付摘要" value={scope} error={tried && !scope.trim() ? "請寫受訪者同意的使用範圍" : null} onChange={(e) => setScope(e.target.value)} />
      <TextField label="審核人（選填）" value={reviewer} onChange={(e) => setReviewer(e.target.value)} />
      <TextField label="受訪者代號（選填）" hint="整份都是同一位受訪者才填；沒填就照逐字稿裡的稱呼分人" value={label} onChange={(e) => setLabel(e.target.value)} />
      <p>{CLOUD_NOTE}</p>
      {upload.isError && <Notice tone="bad" title={upload.error.message || "上傳失敗"} live="alert" level={3} />}
    </Dialog>
  );
}

export function InterviewDialog({ pid, onClose, onSaved }: { pid: string; onClose(): void; onSaved(started: boolean): void }) {
  const info = useInterview(pid, true);
  const { addSession } = useEvidenceActions(pid);
  const [label, setLabel] = useState("");
  const [scope, setScope] = useState("");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [tried, setTried] = useState(false);
  const answered = Object.values(answers).filter((a) => a.trim()).length;

  function submit() {
    setTried(true);
    if (!label.trim() || !scope.trim() || !answered) return;
    addSession.mutate(
      {
        respondent_label: label.trim(), consent_scope: scope.trim(),
        answers: (info.data?.questions ?? []).map((q) => ({ question_id: q.id, answer: answers[q.id]?.trim() ?? "", input: "text" })),
      },
      { onSuccess: onSaved },
    );
  }

  return (
    <Dialog title="記錄一場訪談" size="lg" busy={addSession.isPending} dirty={Boolean(label || scope || answered)} onClose={onClose} onSubmit={submit}
      footer={<><Button busy={addSession.isPending} onClick={onClose}>取消</Button><Button variant="primary" type="submit" busy={addSession.isPending}>{addSession.isPending ? "送出中" : "儲存這場訪談"}</Button></>}>
      {info.isPending && <Skeleton label="正在讀取題目" />}
      {info.isError && <Notice tone="bad" title={info.error.message || "讀不到訪談題目"} live="alert" level={3} />}
      {info.data && (
        <>
          <TextField label="受訪者代號（必填）" value={label} error={tried && !label.trim() ? "請填代號" : null} onChange={(e) => setLabel(e.target.value)} />
          <TextField label="同意範圍（必填）" hint={info.data.consent_suggestions[0] ? `例：${info.data.consent_suggestions[0]}` : undefined} value={scope} error={tried && !scope.trim() ? "請寫受訪者同意的使用範圍" : null} onChange={(e) => setScope(e.target.value)} />
          {info.data.questions.map((q, i) => <TextArea key={q.id} label={`${i + 1}. ${q.text}`} value={answers[q.id] ?? ""} onChange={(e) => setAnswers({ ...answers, [q.id]: e.target.value })} />)}
          {tried && !answered && <Notice tone="warn" title="至少回答一題" live="alert" level={3} />}
          <p>{CLOUD_NOTE}</p>
        </>
      )}
      {addSession.isError && <Notice tone="bad" title="沒有收到結果，請先重新讀取" live="alert" level={3} />}
    </Dialog>
  );
}
