/** 原型預覽相關（P11、P15、P18 共用）。 */
import { useState } from "react";
import { Button } from "./Button";
import s from "./Prototype.module.css";

export type Device = "phone" | "tablet" | "web";
const WIDTH: Record<Device, string> = { phone: "375px", tablet: "768px", web: "100%" };

export function PrototypeFrame({ src, title, device = "phone", height = 640 }: { src: string; title: string; device?: Device; height?: number }) {
  return <div className={s.frame} style={{ maxWidth: WIDTH[device] }}><iframe src={src} title={title} height={height} sandbox="allow-scripts allow-forms" /></div>;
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
