/** 外框（docs/12 §5.2、§6；ai-guide-spec §1；.pen 競品超越版）：
 *  頂列（品牌、階段軌、帳號、「AI 引導」開關）＋ 左側專案導覽 ＋ 主內容 ＋ 右側 AI 引導面板。
 *  全站 live region、換頁焦點（有 hash 時改移到該元素）。 */
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Link, Outlet, useLocation, useMatch } from "react-router-dom";
import { GuidePanel } from "../features/guide/components/GuidePanel";
import { StageRail } from "../features/guide/components/StageRail";
import { GUIDE_COPY } from "../features/guide/copy";
import { useGuideStage } from "../features/guide/queries";
import { AnnounceContext, useAnnounce } from "../shared/announce";
import { GuideTargetContext, type GuideTarget } from "../shared/guideTarget";
import { ProjectNav } from "../shared/components/ProjectNav";
import { useProjectName } from "../shared/useProjectName";
import { AccountSwitcher } from "./AccountSwitcher";
import styles from "./AppShell.module.css";

const APP_NAME = "InsightDock";
const PANEL_KEY = "insightdock.guideOpen";

export { useAnnounce };

/** 換頁後把焦點移到該頁 h1（tabIndex=-1），document.title 跟著 h1。
 *  網址帶 #id（面板的「前往」、引用 chip）時，改把焦點移到該元素；資料非同步載入，所以最多等 2 秒。 */
export function useRouteFocus(): void {
  const { pathname, hash, key } = useLocation();
  const first = useRef(true);
  useEffect(() => {
    const h1 = document.querySelector<HTMLHeadingElement>("main h1");
    if (h1) document.title = `${h1.textContent ?? ""}｜${APP_NAME}`;
    if (hash) {
      const id = decodeURIComponent(hash.slice(1));
      let tries = 0;
      const timer = window.setInterval(() => {
        const el = document.getElementById(id);
        if (el || ++tries > 40) {
          window.clearInterval(timer);
          if (el) {
            if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
            el.scrollIntoView?.({ block: "center" });
            el.focus();
          }
        }
      }, 50);
      first.current = false;
      return () => window.clearInterval(timer);
    }
    if (h1) {
      if (first.current) {
        first.current = false; // 第一次載入不搶焦點，讓使用者從頁首開始
        return;
      }
      h1.setAttribute("tabindex", "-1");
      h1.focus();
    }
  }, [pathname, hash, key]);
}

export function AppShell({ children }: { children?: ReactNode }) {
  const [message, setMessage] = useState("");
  const announce = useCallback((m: string) => {
    // 先清空再寫入，同一句話重複時也會被重新播報
    setMessage("");
    window.setTimeout(() => setMessage(m), 30);
  }, []);
  useRouteFocus();

  // 專案內的頁面才有專案導覽、階段軌與 AI 面板；他案或不存在時都不顯示
  const projectId = useMatch("/projects/:pid/*")?.params.pid;
  const { project } = useProjectName(projectId ?? "");
  const inProject = !!projectId && !!project;
  const stage = useGuideStage(inProject ? projectId : undefined);

  const [guideTarget, setGuideTarget] = useState<GuideTarget | null>(null);
  const [open, setOpen] = useState(() => sessionStorage.getItem(PANEL_KEY) !== "closed");
  const toggleRef = useRef<HTMLButtonElement>(null);
  const titleRef = useRef<HTMLHeadingElement>(null);
  const justToggled = useRef(false);
  const setPanel = (v: boolean) => {
    sessionStorage.setItem(PANEL_KEY, v ? "open" : "closed");
    justToggled.current = true;
    setOpen(v);
  };
  // 開啟時焦點到面板標題；收合時焦點回開關（ai-guide-spec §5）
  useEffect(() => {
    if (!justToggled.current) return;
    justToggled.current = false;
    if (open) titleRef.current?.focus();
    else toggleRef.current?.focus();
  }, [open]);

  return (
    <AnnounceContext.Provider value={{ announce }}>
      <GuideTargetContext.Provider value={{ target: guideTarget, setTarget: setGuideTarget }}>
      <div id="app-shell">
        <p className={styles.demoBar} role="note">
          demo 原型環境：資料存在記憶體，後端重啟就會清空。
        </p>
        <header className={styles.header}>
          <Link to="/projects" className={styles.brand}>
            <span className={styles.brandMark} aria-hidden="true" />
            {APP_NAME}
          </Link>
          {inProject && stage.data && <StageRail projectId={projectId!} stages={stage.data.stages} />}
          <span className={styles.spacer} />
          <AccountSwitcher />
          {inProject && (
            <button
              type="button"
              ref={toggleRef}
              className={styles.toggle}
              aria-expanded={open}
              aria-controls="ai-panel"
              onClick={() => setPanel(!open)}
            >
              {open ? GUIDE_COPY.toggleClose : GUIDE_COPY.toggleOpen}
            </button>
          )}
        </header>
        <div className={styles.body}>
          {inProject && <ProjectNav projectId={projectId!} />}
          <main className={styles.main}>{children ?? <Outlet />}</main>
          {inProject && open && <GuidePanel ref={titleRef} projectId={projectId!} onClose={() => setPanel(false)} />}
        </div>
      </div>
      <div role="status" aria-live="polite" className="sr-only" data-testid="live-region">
        {message}
      </div>
      </GuideTargetContext.Provider>
    </AnnounceContext.Provider>
  );
}
