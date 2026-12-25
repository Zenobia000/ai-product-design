/** 原型預覽相關（P11、P15、P18 共用）。 */
import { useState } from "react";
import { Button } from "./Button";
import s from "./Prototype.module.css";

export type Device = "phone" | "tablet" | "web";
const WIDTH: Record<Device, string> = { phone: "375px", tablet: "768px", web: "100%" };

/** 原型裡的程式要當自己的來源才載得到自己的檔案；但只有來源和主畫面不同時才給，同源加上 allow-scripts 等於沒有沙箱。 */
const sandboxFor = (src: string, downloads: boolean) => {
  const url = new URL(src, location.href);
  const separate = (url.protocol === "http:" || url.protocol === "https:") && url.origin !== location.origin;
  return `allow-scripts allow-forms${separate ? " allow-same-origin" : ""}${separate && downloads ? " allow-downloads" : ""}`;
};

/** downloads：只給我們產生的原型（有「匯出」與「複製」元件），也才給寫入剪貼簿；使用者上傳的網站不給。 */
export function PrototypeFrame({ src, title, device = "phone", height = 640, downloads = false }: { src: string; title: string; device?: Device; height?: number; downloads?: boolean }) {
  const sandbox = sandboxFor(src, downloads);
  // sandbox 只在載入當下生效，所以權限變了要重新載入（key）
  return <div className={s.frame} style={{ maxWidth: WIDTH[device] }}><iframe key={sandbox} src={src} title={title} height={height} sandbox={sandbox} allow={sandbox.includes("allow-downloads") ? "clipboard-write" : undefined} /></div>;
}

export function FileBar({ name, url, downloadUrl }: { name: string; url: string; downloadUrl?: string | undefined }) {
  const [copied, setCopied] = useState(false);
  const copy = () => navigator.clipboard.writeText(new URL(url, location.href).href).then(() => setCopied(true), () => setCopied(false));
  return (
    <div className={s.bar}>
      <b>{name}</b>
      <Button small onClick={copy}>{copied ? "已複製" : "複製連結"}</Button>
      {downloadUrl && <a href={downloadUrl} download>下載 HTML</a>}
      <span className="sr-only" role="status">{copied ? "已複製" : ""}</span>
    </div>
  );
}

export function VersionSelect({ versions, value, onChange, label = "版本", describe }: { versions: number[]; value: number; onChange(v: number): void; label?: string; describe?: (v: number) => string }) {
  return (
    <label className={s.version}>{label}
      <select value={value} onChange={(e) => onChange(Number(e.target.value))}>{versions.map((v) => <option key={v} value={v}>v{v}{describe?.(v)}</option>)}</select>
    </label>
  );
}

/** 整張卡不是按鈕，只有「開啟報告」可按，避免按鈕包按鈕。 */
export function EntryCard({ title, summary, conclusion, facts, onOpen }: { title: string; summary: string; conclusion?: string | undefined; facts?: string[]; onOpen(): void }) {
  return <section className={s.entry}><h2>{title}</h2>{conclusion && <p>{conclusion}</p>}{facts && <ul>{facts.map((x) => <li key={x}>{x}</li>)}</ul>}<p>{summary}</p><div className={s.entryAction}><Button variant="primary" onClick={onOpen}>開啟報告</Button></div></section>;
}
