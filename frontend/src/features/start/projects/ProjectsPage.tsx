/** P02 全部專案：等你決定的排最前面。 */
import { Link } from "react-router";
import { useProjects } from "../../../shared/api/queries";
import { PRODUCT_NAME } from "../../../shared/ui/brand";
import { ago } from "../../../shared/time";
import { Button, LinkButton } from "../../../shared/ui/Button";
import { Notice } from "../../../shared/ui/Notice";
import { EmptyState, Skeleton } from "../../../shared/ui/States";
import { Tag } from "../../../shared/ui/Tag";

export function ProjectsPage() {
  const query = useProjects();
  const rows = [...(query.data ?? [])].sort(
    (a, b) => Number(Boolean(b.pending_action)) - Number(Boolean(a.pending_action)) || b.updated_at.localeCompare(a.updated_at),
  );
  return (
    <main style={{ maxWidth: 800, margin: "0 auto", padding: "var(--pv-space-44)", display: "grid", gap: "var(--pv-space-16)" }}>
      <p><Link to="/">{PRODUCT_NAME}</Link></p>
      <h1>全部專案</h1>
      <div><LinkButton to="/" variant="primary">新增專案</LinkButton></div>
      {query.isPending && <Skeleton />}
      {query.isError && (
        <Notice tone="warn" title="讀不到專案清單" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />
      )}
      {query.isSuccess && rows.length === 0 && <EmptyState title="還沒有專案" />}
      <ul style={{ display: "grid", gap: "var(--pv-space-8)", margin: 0, padding: 0, listStyle: "none" }}>
        {rows.map((p) => (
          <li key={p.id} style={{ display: "flex", flexWrap: "wrap", gap: "var(--pv-space-12)", alignItems: "center", padding: "var(--pv-space-14)", border: "1px solid var(--pv-border-card)", borderRadius: "var(--pv-radius-12)", background: "var(--pv-bg-surface)" }}>
            <Link to={`/projects/${p.id}`}>{p.short_title ?? p.title}</Link>
            <Tag tone="plain">{p.mode === "1to100" ? "1→100" : "0→1"}</Tag>
            {p.pending_action && <Tag tone="warn">{p.pending_action.label}</Tag>}
            {p.paused && <Tag tone="warn">已暫停</Tag>}
            {p.status_label !== p.pending_action?.label && <span>{p.status_label}</span>}
            <span style={{ marginLeft: "auto", color: "var(--pv-text-tertiary)" }}>{ago(p.updated_at)}</span>
          </li>
        ))}
      </ul>
    </main>
  );
}
