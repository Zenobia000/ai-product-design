import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useLocation } from "react-router";
import { PRODUCT_NAME } from "../shared/ui/brand";
import { StageRail, type StageItem } from "../shared/ui/StageRail";
import { Tag } from "../shared/ui/Tag";
import type { NavItem } from "./nav";
import s from "./AppShell.module.css";

export type ProjectHeader = { name: string; statusLabel?: string | undefined };
export type AppShellProps = {
  project: ProjectHeader;
  nav: NavItem[];
  stages: StageItem[];
  saved?: "saved" | "saving" | "unsaved";
  /** 右欄：對話、最多一張決定卡、輸入框 */
  aside?: ReactNode;
  children: ReactNode;
};

// 外殼每頁重新掛載，這兩個值要記在模組層
const wide = () => typeof matchMedia !== "function" || matchMedia("(min-width: 1280px)").matches;
let lastPath: string | null = null;
let navChoice: boolean | null = null;

const SAVED = { saved: "已儲存", saving: "儲存中", unsaved: "尚未儲存" } as const;

export function AppShell({ project, nav, stages, saved, aside, children }: AppShellProps) {
  const [open, setOpen] = useState(() => wide() && (navChoice ?? true));
  const main = useRef<HTMLElement>(null);
  const { pathname } = useLocation();
  // 只有寬螢幕記住收合選擇；較窄時換頁就收起
  useEffect(() => { if (!wide()) setOpen(false); }, [pathname]);
  // 換頁後焦點移到標題；第一次載入不搶焦點。
  useEffect(() => {
    const changed = lastPath !== null && lastPath !== pathname;
    lastPath = pathname;
    if (!changed) return;
    const heading = main.current?.querySelector("h1");
    heading?.setAttribute("tabindex", "-1");
    heading?.focus();
  }, [pathname]);

  return (
    <div className={s.shell} data-nav={open ? "open" : "closed"}>
      <a className={s.skip} href="#main">跳到主要內容</a>
      <header className={s.top}>
        <button type="button" className={s.toggle} aria-expanded={open} aria-controls="project-nav" onClick={() => { if (wide()) navChoice = !open; setOpen(!open); }}>
          <span aria-hidden="true">☰</span><span className="sr-only">專案選單</span>
        </button>
        <Link to="/" className={s.brand}>{PRODUCT_NAME}</Link>
        <div className={s.stages}><StageRail stages={stages} /></div>
        <span className={s.saved}>{saved ? SAVED[saved] : ""}</span>
      </header>
      <nav id="project-nav" className={s.nav} aria-label="專案">
        <p className={s.project}>{project.name}</p>
        {project.statusLabel && <p className={s.status}>{project.statusLabel}</p>}
        <ul>
          {nav.map((item) => (
            <li key={item.id}>
              {item.state === "open" && item.to ? (
                <Link to={item.to} aria-current={item.current ? "page" : undefined}>
                  {item.label}
                  {item.waiting && <Tag tone="warn">等你</Tag>}
                  {item.stale && <Tag tone="stale">舊版</Tag>}
                </Link>
              ) : (
                <span className={s.off}>{item.label}<small>{item.reason}</small></span>
              )}
            </li>
          ))}
        </ul>
        <p className={s.back}><Link to="/projects">全部專案</Link></p>
      </nav>
      <main id="main" className={s.main} ref={main} tabIndex={-1}>{children}</main>
      {aside ? <aside className={s.aside} aria-label="對話與決定">{aside}</aside> : <div className={s.aside} data-empty />}
    </div>
  );
}
