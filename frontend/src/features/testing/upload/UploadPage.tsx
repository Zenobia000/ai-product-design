/** P12 上傳產品介面（mvp-screens.md §1.4）。專案要送出後才建立，所以不套 ProjectShell。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState, type DragEvent } from "react";
import { useNavigate } from "react-router";
import { AppShell } from "../../../app/AppShell";
import { CardJump } from "../../../app/CardJump";
import { ApiFailure, api, post } from "../../../shared/api/client";
import type { Schemas } from "../../../shared/api/types";
import { Choice, ComingSoon, DecisionCard, Notice, TextArea, TextField, type StageItem } from "../../../shared/ui";
import { uploadMessage } from "./errors";
import s from "./UploadPage.module.css";

// 上傳專案的前三站沒做過，不可打勾。
const STAGES: StageItem[] = [
  { id: "clarify", state: "skipped" }, { id: "research", state: "skipped" }, { id: "design", state: "skipped" },
  { id: "develop", state: "current" }, { id: "verify", state: "idle" },
];

const DEFAULT_EXTENSIONS = [".html", ".zip"];

export const toBase64 = (file: File) =>
  new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",")[1] ?? "");
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });

const megabytes = (bytes: number) => `${Math.round((bytes / 1024 / 1024) * 10) / 10} MB`;

type Cloud = "yes" | "no";

export function UploadPage() {
  const navigate = useNavigate();
  const client = useQueryClient();
  const [file, setFile] = useState<File>();
  const [fileError, setFileError] = useState<string>();
  const [description, setDescription] = useState("");
  const [name, setName] = useState("");
  const [cloud, setCloud] = useState<Cloud>();

  // 大小上限由後端給；讀不到就不在前端擋，交給後端判斷。
  const limits = useQuery({ queryKey: ["upload-limits"], queryFn: () => api<Schemas["UploadLimits"]>("/upload-limits") }).data;
  const tooLarge = file && limits && file.size > limits.max_bytes
    ? `「${file.name}」超過大小上限 ${megabytes(limits.max_bytes)}` : undefined;

  const extensions = limits?.extensions ?? DEFAULT_EXTENSIONS;
  // 檔案掉在虛線框外時，瀏覽器預設會開啟它而離開這一頁。
  useEffect(() => {
    const block = (event: Event) => event.preventDefault();
    window.addEventListener("dragover", block);
    window.addEventListener("drop", block);
    return () => { window.removeEventListener("dragover", block); window.removeEventListener("drop", block); };
  }, []);

  const create = useMutation({
    mutationFn: async (upload: File) => {
      const body: Schemas["UploadProject"] = {
        name: name.trim(), description: description.trim(), external_ok: true,
        file: { name: upload.name, data: await toBase64(upload) },
      };
      return post<{ id: string }>("/projects/upload", body);
    },
    onSuccess: (project) => {
      void client.invalidateQueries({ queryKey: ["projects"] });
      void navigate(`/projects/${project.id}/testing/personas`);
    },
  });
  const busy = create.isPending;

  const choose = (next: File | undefined) => {
    if (!next) return;
    create.reset();
    if (!extensions.some((x) => next.name.toLowerCase().endsWith(x))) {
      setFile(undefined);
      setFileError(`「${next.name}」格式不對，只收 ${extensions.join(" 或 ")}`);
      return;
    }
    setFileError(undefined);
    setFile(next);
  };
  const drop = (event: DragEvent) => {
    event.preventDefault();
    if (!busy) choose(event.dataTransfer.files[0]);
  };

  const missing = [!file && "產品介面", !description.trim() && "產品描述", !name.trim() && "專案名稱", !cloud && "資料能否外送"].filter(Boolean);
  const blockedReason = cloud === "no"
    ? "這一版沒有接地端模型，含機敏資料的介面還不能測"
    : missing.length ? `還缺：${missing.join("、")}` : tooLarge;

  // 後端有回應的錯誤指在上傳區下方；沒收到回應的留在決定卡。
  const rejected = create.error instanceof ApiFailure ? uploadMessage(create.error) : undefined;
  const uploadError = fileError ?? tooLarge ?? rejected;

  return (
    <AppShell
      project={{ name: "新專案" }}
      nav={[]}
      stages={STAGES}
      aside={
        <DecisionCard
          kind="fill"
          title="填好就能建立測試計畫"
          busy={busy}
          error={create.error && !rejected ? "沒有收到結果，請先到全部專案確認是否已建立" : undefined}
          primary={{ label: busy ? "上傳中" : "建立測試計畫", blockedReason, onClick: () => { if (file) create.mutate(file); } }}
        >
          <p>建立後會請你確認受測人設與測試計畫。</p>
        </DecisionCard>
      }
    >
      <h1>上傳產品介面</h1>
      <CardJump />
      <fieldset className={s.form} disabled={busy}>
        <section className={s.card} aria-labelledby="upload-file">
          <h2 id="upload-file">產品介面</h2>
          <div className={s.drop} onDragOver={(e) => e.preventDefault()} onDrop={drop}>
            <p>把 .html 或 .zip 檔拖到這裡，或</p>
            {/* 原生選檔鈕的文字跟著作業系統語言，所以視覺隱藏，用 label 當按鈕；鍵盤焦點仍在 input。 */}
            <input id="upload-input" className="sr-only" type="file" accept={extensions.join(",")} aria-describedby={uploadError ? "upload-error" : undefined}
              onChange={(e) => { choose(e.target.files?.[0]); e.target.value = ""; }} />
            <label className={s.pick} htmlFor="upload-input">選擇檔案</label>
            {limits && <p>大小上限 {megabytes(limits.max_bytes)}</p>}
            <p className={s.picked} role="status">{file ? `已選：${file.name}` : "尚未選擇檔案"}</p>
          </div>
          {uploadError && <div id="upload-error"><Notice tone="bad" title={uploadError} live="alert" /></div>}
          <ComingSoon label="匯入 Figma 連結" />
        </section>
        <section className={s.card} aria-labelledby="upload-about">
          <h2 id="upload-about">產品描述</h2>
          <TextArea label="這個產品是做什麼的" hint="可以寫這些：給誰用、主要想完成什麼事、你最擔心哪裡卡住" rows={5} maxLength={4000}
            value={description} onChange={(e) => setDescription(e.target.value)} />
        </section>
        <section className={s.card} aria-labelledby="upload-project">
          <h2 id="upload-project">專案</h2>
          <TextField label="專案名稱" maxLength={200} value={name} onChange={(e) => setName(e.target.value)} />
          <Choice legend="這份資料能不能送到雲端 AI" value={cloud ? [cloud] : []} onChange={(v) => setCloud(v[0] as Cloud)}
            options={[
              { value: "yes", label: "可以送到雲端 AI", description: "上傳的內容與描述會送到 Claude" },
              { value: "no", label: "含機敏資料，或不確定" },
            ]} />
        </section>
      </fieldset>
    </AppShell>
  );
}
