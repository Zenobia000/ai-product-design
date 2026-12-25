import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useLocation } from "react-router";
import { PRODUCT_NAME } from "../shared/ui/brand";
import { StageRail, type StageItem } from "../shared/ui/StageRail";
import { Tag } from "../shared/ui/Tag";
import { useNarrow } from "../shared/ui/useNarrow";
import { CardContext, type CardTarget } from "./CardJump";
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
  /** 手機寬度時右欄排在內容前面。只有 P04 用：回答問題是那頁的主要工作。 */
  cardFirst?: boolean | undefined;
  children: ReactNode;
};

/** 右欄裡的決定卡或暫停卡；手機寬度且排在內容之後時，提供跳轉。 */
function useCardTarget(aside: HTMLElement | null, enabled: boolean): CardTarget {
  const [label, setLabel] = useState<string | null>(null);
  useEffect(() => {
    if (!enabled || !aside) return setLabel(null);
    const read = () => {
      const card = aside.querySelector<HTMLElement>("[data-card]");
      setLabel(!card ? null : card.dataset.card === "paused" ? "已暫停：花費到上限了" : `等你決定：${card.querySelector("h2")?.textContent ?? ""}`);
    };
    read();
    const observer = new MutationObserver(read);
    observer.observe(aside, { subtree: true, childList: true, characterData: true });
    return () => observer.disconnect();
  }, [aside, enabled]);
  if (!label) return null;
  return {
    label,
    go() {
      const heading = aside?.querySelector<HTMLElement>("[data-card] h2");
      heading?.setAttribute("tabindex", "-1");
      heading?.focus();
      heading?.scrollIntoView?.({ behavior: "smooth", block: "center" });
    },
  };
}

// 外殼每頁重新掛載，這兩個值要記在模組層
const wide = () => typeof matchMedia !== "function" || matchMedia("(min-width: 1280px)").matches;
let lastPath: string | null = null;
let navChoice: boolean | null = null;

const SAVED = { saved: "已儲存", saving: "儲存中", unsaved: "尚未儲存" } as const;

export function AppShell({ project, nav, stages, saved, aside, cardFirst = false, children }: AppShellProps) {
  const narrow = useNarrow();
  const [asideEl, setAsideEl] = useState<HTMLElement | null>(null);
  const card = useCardTarget(asideEl, narrow && !cardFirst);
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

  const content = <main key="main" id="main" className={s.main} ref={main} tabIndex={-1}><CardContext.Provider value={card}>{children}</CardContext.Provider></main>;
  const side = aside
    ? <aside key="aside" ref={setAsideEl} className={s.aside} aria-label="對話與決定">{aside}</aside>
    : <div key="aside" className={s.aside} data-empty />;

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
      {/* 手機寬度直排時，DOM 順序就是畫面順序 */}
      {narrow && cardFirst ? [side, content] : [content, side]}
    </div>
  );
}
