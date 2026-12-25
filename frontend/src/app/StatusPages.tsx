/** 共用的「找不到／尚未開放」頁，以及還沒做的頁面佔位。 */
import { useLocation, useParams } from "react-router";
import { Button, LinkButton } from "../shared/ui/Button";
import { ProjectShell } from "./ProjectShell";

function Page({ title, body, to, label }: { title: string; body: string; to: string; label: string }) {
  return (
    <main style={{ maxWidth: 560, margin: "0 auto", padding: "var(--pv-space-44)", display: "grid", gap: "var(--pv-space-16)", justifyItems: "start" }}>
      <h1>{title}</h1>
      <p>{body}</p>
      <LinkButton to={to} variant="primary">{label}</LinkButton>
    </main>
  );
}

export function NotFoundPage() {
  return <Page title="找不到這一頁" body="網址可能打錯了，或專案已經不在。" to="/projects" label="回全部專案" />;
}

/** 畫面程式出錯時的落點，取代框架預設的英文錯誤頁。 */
export function RouteErrorPage() {
  const { pathname } = useLocation();
  const pid = pathname.match(/^\/projects\/([^/]+)/)?.[1];
  return (
    <main style={{ maxWidth: 560, margin: "0 auto", padding: "var(--pv-space-44)", display: "grid", gap: "var(--pv-space-16)", justifyItems: "start" }}>
      <h1>這一頁出錯了</h1>
      <p>重新載入通常就能繼續，已做好的結果不受影響。</p>
      <Button variant="primary" onClick={() => window.location.reload()}>重新載入</Button>
      <LinkButton to={pid ? `/projects/${pid}` : "/projects"}>{pid ? "回專案總覽" : "回全部專案"}</LinkButton>
    </main>
  );
}

export function ComingSoonPage() {
  const { pid } = useParams();
  return <Page title="這個功能尚未開放" body="這一版先不做。" to={pid ? `/projects/${pid}` : "/projects"} label={pid ? "回專案總覽" : "回全部專案"} />;
}

/** 還沒做的專案頁。各 feature 做到時換掉自己的那一個。 */
export const PlaceholderPage = ({ title }: { title: string }) => (
  <ProjectShell title={title}>
    <p>這一頁還在製作中。</p>
  </ProjectShell>
);
