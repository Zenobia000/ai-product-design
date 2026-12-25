/** 附件（圖片、文件、網址）：首頁與專案對話框共用。限制照後端 CreateProject／PostMessage。 */
import { useRef, useState } from "react";
import { Button } from "./Button";
import { Dialog } from "./Dialog";
import { TextField } from "./Field";
import s from "./Attachments.module.css";

export type Doc = { name: string; text?: string; data?: string };
export type AttachmentValue = { images: { name: string; data: string }[]; files: Doc[]; urls: string[] };
export const NO_ATTACHMENTS: AttachmentValue = { images: [], files: [], urls: [] };

/** 送 API 用：沒有附件的欄位不帶。 */
export const attachmentBody = ({ images, files, urls }: AttachmentValue) => ({
  ...(images.length && { images: images.map((i) => i.data) }),
  ...(files.length && { files }),
  ...(urls.length && { urls }),
});
export const hasAttachments = (v: AttachmentValue) => v.images.length + v.files.length + v.urls.length > 0;

const MB = 1024 * 1024;
const readDataUrl = (file: File) =>
  new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });

/** 回傳新的值，或是哪個檔案為什麼不能附。 */
export async function addFiles(value: AttachmentValue, list: File[]): Promise<{ value: AttachmentValue; error: string }> {
  const next = { images: [...value.images], files: [...value.files], urls: value.urls };
  const fail = (error: string) => ({ value: next, error });
  for (const file of list) {
    const { name, size, type } = file;
    if (/^audio\//.test(type) || /\.(mp3|m4a|wav|ogg|flac)$/i.test(name)) return fail(`「${name}」不能附：錄音檔要先有語音辨識模型。可以按語音輸入直接說。`);
    if (size === 0) return fail(`「${name}」是空的。`);
    if (/^image\/(png|jpeg|webp)$/.test(type)) {
      if (size > 1.5 * MB) return fail(`「${name}」太大了：每張圖最多 1.5 MB。`);
      if (next.images.length >= 3) return fail("圖片最多附 3 張。");
      next.images.push({ name, data: await readDataUrl(file) });
      continue;
    }
    const isText = /\.(txt|md|csv)$/i.test(name);
    if (!isText && !/\.(pdf|docx)$/i.test(name)) return fail(`「${name}」不能附：只收圖片、.txt、.md、.csv、.pdf、.docx。`);
    if (size > (isText ? 0.2 * MB : 5 * MB)) return fail(`「${name}」太大了：${isText ? "文字檔最多 200 KB" : "PDF 與 Word 最多 5 MB"}。`);
    if (next.files.length >= 3) return fail("文件最多附 3 個。");
    next.files.push(isText ? { name, text: await file.text() } : { name, data: (await readDataUrl(file)).split(",")[1] ?? "" });
  }
  return fail("");
}

export function Attachments({ value, onChange, disabled = false }: { value: AttachmentValue; onChange(v: AttachmentValue): void; disabled?: boolean }) {
  const input = useRef<HTMLInputElement>(null);
  const [error, setError] = useState("");
  const [url, setUrl] = useState<string | null>(null);
  const [urlError, setUrlError] = useState("");

  const chips = [
    ...value.images.map((x, i) => ({ key: `i${i}`, label: x.name, remove: () => onChange({ ...value, images: value.images.filter((_, k) => k !== i) }) })),
    ...value.files.map((x, i) => ({ key: `f${i}`, label: x.name, remove: () => onChange({ ...value, files: value.files.filter((_, k) => k !== i) }) })),
    ...value.urls.map((x, i) => ({ key: `u${i}`, label: x, remove: () => onChange({ ...value, urls: value.urls.filter((_, k) => k !== i) }) })),
  ];

  function addUrl() {
    const text = (url ?? "").trim();
    if (!/^https?:\/\/\S+$/i.test(text)) return setUrlError("網址要以 http:// 或 https:// 開頭。");
    if (value.urls.length >= 3) return setUrlError("網址最多附 3 個。");
    onChange({ ...value, urls: [...value.urls, text] });
    setUrl(null);
  }

  return (
    <div className={s.wrap}>
      {chips.length > 0 && (
        <ul className={s.chips}>
          {chips.map((c) => (
            <li key={c.key}>
              <span>{c.label}</span>
              <button type="button" aria-label={`拿掉 ${c.label}`} disabled={disabled} onClick={c.remove}>✕</button>
            </li>
          ))}
        </ul>
      )}
      {error && <p className={s.error} role="alert">{error}</p>}
      <div className={s.actions}>
        <input ref={input} type="file" multiple hidden accept="image/png,image/jpeg,image/webp,.txt,.md,.csv,.pdf,.docx"
          onChange={(e) => {
            const files = Array.from(e.target.files ?? []);
            e.target.value = "";
            void addFiles(value, files).then((r) => { setError(r.error); onChange(r.value); });
          }} />
        <Button small blockedReason={disabled} onClick={() => input.current?.click()}>附加檔案</Button>
        <Button small blockedReason={disabled} onClick={() => { setUrl(""); setUrlError(""); }}>附網址</Button>
      </div>
      {url !== null && (
        <Dialog title="附上網址" size="sm" onClose={() => setUrl(null)} onSubmit={addUrl}
          footer={<><Button onClick={() => setUrl(null)}>取消</Button><Button variant="primary" type="submit">加入</Button></>}>
          <TextField label="網址" hint="系統會讀網頁的文字" type="url" value={url} error={urlError} onChange={(e) => setUrl(e.target.value)} />
        </Dialog>
      )}
    </div>
  );
}
