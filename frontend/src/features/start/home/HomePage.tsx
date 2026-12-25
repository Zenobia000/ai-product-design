/** P01 首頁：說出想法。0→1 是假資料 MVP，不問外送（使用者 2026-12-25）。 */
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { ApiFailure, post } from "../../../shared/api/client";
import { useProjects } from "../../../shared/api/queries";
import type { ProjectSummary } from "../../../shared/api/types";
import { ago } from "../../../shared/time";
import { Attachments, NO_ATTACHMENTS, addFiles, attachmentBody, hasAttachments } from "../../../shared/ui/Attachments";
import { PRODUCT_NAME } from "../../../shared/ui/brand";
import { Button, LinkButton } from "../../../shared/ui/Button";
import { appendText, useSpeech, type SpeechError } from "../../../shared/ui/MicButton";
import { Notice } from "../../../shared/ui/Notice";
import { Skeleton } from "../../../shared/ui/States";
import s from "./HomePage.module.css";

const MAX = 500;
const SPEECH: Record<SpeechError, string> = { "": "", denied: "麥克風權限被拒絕，可以改用打字", unheard: "沒有聽清楚，請再試一次" };

const MicIcon = () => (
  <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
    <rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
  </svg>
);
const StopIcon = () => <svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" /></svg>;

export function HomePage() {
  const navigate = useNavigate();
  const client = useQueryClient();
  const list = useProjects();
  const projects = list.data ?? [];
  const [idea, setIdea] = useState<string>((useLocation().state as { idea?: string } | null)?.idea ?? "");
  const [attached, setAttached] = useState(NO_ATTACHMENTS);
  const [attachError, setAttachError] = useState("");
  const [sidebar, setSidebar] = useState<boolean | null>(null);
  const wide = typeof matchMedia !== "function" || matchMedia("(min-width: 768px)").matches;
  const open = sidebar ?? (wide && (projects.length > 0 || list.isError));
  const resume = projects.find((p) => p.pending_action) ?? projects.find((p) => p.phase !== "closed");

  const create = useMutation({
    mutationFn: () =>
      // 後端預設略過辯論、問卷、真人證據（P06～P08），要明說開啟
      post<ProjectSummary>("/projects", { idea: idea.trim(), options: { validation: "on" }, ...attachmentBody(attached) }),
    onSuccess: (project) => {
      void client.invalidateQueries({ queryKey: ["projects"] });
      navigate(`/projects/${project.id}/discovery/intake`);
    },
  });
  const empty = !idea.trim() && !hasAttachments(attached);
  const speech = useSpeech((text) => setIdea((v) => appendText(v, text, MAX)));
  const [adding, setAdding] = useState(false);
  const submit = () => {
    if (empty || create.isPending) return;
    speech.stop();
    create.mutate();
  };
  const speechStatus = create.isPending ? "" : speech.listening ? "正在聽…再按一下停止" : SPEECH[speech.error] || (idea ? "" : "按一下開始說");
  const drop = (files: FileList) => void addFiles(attached, Array.from(files)).then((r) => { setAttached(r.value); setAttachError(r.error); });
  // 後端的 422 是白話原因（附件不合格等），其他錯誤用固定句子
  const failure = create.error instanceof ApiFailure && create.error.status === 422 ? create.error.message : "建立失敗，請再試一次";

  return (
    <div className={s.page}>
      {open && (
        <aside className={s.sidebar} aria-label="專案">
          <div className={s.sideHead}><b className={s.brand}>{PRODUCT_NAME}</b><Button variant="quiet" small aria-expanded onClick={() => setSidebar(false)}>收合</Button></div>
          <p className={s.label}>最近的專案</p>
          {list.isPending && <Skeleton lines={2} />}
          {list.isError && <Notice tone="warn" title="讀不到專案清單" live="alert" level={2} actions={<Button small onClick={() => void list.refetch()}>再試一次</Button>} />}
          {list.isSuccess && projects.length === 0 && <p className={s.hint}>還沒有專案，說出你的第一個想法吧</p>}
          <ul className={s.recent}>
            {projects.slice(0, 4).map((p) => (
              <li key={p.id}>
                <Link to={`/projects/${p.id}`}>
                  <b>{p.short_title ?? p.title}</b>
                  <small>{p.pending_action?.label ?? p.status_label}・{ago(p.updated_at)}</small>
                </Link>
              </li>
            ))}
          </ul>
          <Link to="/projects">全部專案</Link>
        </aside>
      )}
      <main className={s.main}>
        <div className={s.top}>
          {!open && <><b className={s.brand}>{PRODUCT_NAME}</b><Button variant="quiet" small aria-expanded={false} onClick={() => setSidebar(true)}>展開專案</Button></>}
          {resume && <span className={s.resume}><LinkButton to={`/projects/${resume.id}`}>繼續「{resume.short_title ?? resume.title}」</LinkButton></span>}
        </div>
        {/* 日出裝飾：只在主區、在內容底下，不含任何文字 */}
        <div className={s.scene} aria-hidden="true"><i className={s.glow} /><i className={s.sun} /><i className={s.ground} /></div>
        <div className={s.stage}>
          <div className={s.heading}>
            <h1 className={s.title}>想讓哪個點子接受現實的考驗？</h1>
            <p>想法再亂、痛點再無解都可以丟進來，為你指點迷津是我的工作。</p>
          </div>
          <form className={s.composer} onSubmit={(e) => { e.preventDefault(); submit(); }}
            onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); drop(e.dataTransfer.files); }}>
            <textarea id="idea" aria-label="你的想法" value={idea} maxLength={MAX} rows={2} placeholder="文件、圖片、網址，有什麼丟什麼"
              onChange={(e) => setIdea(e.target.value)}
              onPaste={(e) => { if (e.clipboardData.files.length) { e.preventDefault(); drop(e.clipboardData.files); } }}
              onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }} />
            {(adding || hasAttachments(attached)) && <Attachments value={attached} onChange={setAttached} disabled={create.isPending} />}
            {attachError && <p role="alert" className={s.error}>{attachError}</p>}
            <div className={s.send}>
              <button type="button" className={s.add} aria-label="加入附件" aria-expanded={adding} disabled={create.isPending} onClick={() => setAdding(!adding)}>
                <span aria-hidden="true">＋</span>
              </button>
              <span className={s.speech} role="status">{speech.supported ? speechStatus : ""}</span>
              {(!speech.supported || !empty || create.isPending) && (
                <Button type="submit" variant="primary" busy={create.isPending} blockedReason={empty}>{create.isPending ? "建立中" : "送出"}</Button>
              )}
              {speech.supported && (
                <button type="button" className={s.mic} data-listening={speech.listening || undefined} disabled={create.isPending}
                  aria-label={speech.listening ? "停止語音輸入" : "開始語音輸入"} title="語音由瀏覽器辨識" onClick={speech.toggle}>
                  {speech.listening ? <StopIcon /> : <MicIcon />}
                </button>
              )}
            </div>
          </form>
          {create.isError && <Notice tone="bad" title={failure} live="alert" />}
          <p className={s.hint}>示範版請勿輸入真實個資。</p>
          <div className={s.entries}>
            <button type="button" className={s.entry} onClick={() => document.getElementById("idea")?.focus()}><b>0→1</b>　找方向　我有一個想法</button>
            <Link className={s.entry} to="/upload"><b>1→100</b>　做測試　我已經有原型或產品</Link>
          </div>
        </div>
        <div className={s.space} />
      </main>
    </div>
  );
}
