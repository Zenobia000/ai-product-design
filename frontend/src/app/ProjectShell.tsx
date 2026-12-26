/** 專案內頁面的入口：讀專案、組左欄與階段列、開唯一一條 SSE。頁面只要給標題、右欄與內容。 */
import type { ReactNode } from "react";
import { useLocation, useParams } from "react-router";
import { ApiFailure } from "../shared/api/client";
import { useFlow, useProject } from "../shared/api/queries";
import type { ProjectSummary } from "../shared/api/types";
import { useProjectEvents } from "../shared/api/useProjectEvents";
import { Button } from "../shared/ui/Button";
import { Notice } from "../shared/ui/Notice";
import { Skeleton } from "../shared/ui/States";
import { AppShell } from "./AppShell";
import { CardJump } from "./CardJump";
import { NotFoundPage } from "./StatusPages";
import { buildNav, buildStages } from "./nav";

export type ProjectShellProps = {
  title: string;
  /** 標題列右側，例如「重做這一步」 */
  actions?: ReactNode;
  aside?: ReactNode | ((ctx: ShellContext) => ReactNode);
  saved?: "saved" | "saving" | "unsaved";
  /** 手機寬度時右欄排在內容前面（只有 P04） */
  cardFirst?: boolean;
  children: ReactNode | ((ctx: ShellContext) => ReactNode);
};
export type ShellContext = { project: ProjectSummary; connection: "live" | "reconnecting" };

export function ProjectShell({ title, actions, aside, saved, cardFirst, children }: ProjectShellProps) {
  const { pid } = useParams();
  const query = useProject(pid);
  const connection = useProjectEvents(pid);
  const flow = useFlow(pid).data;
  const { pathname, state } = useLocation();
  const notice = (state as { notice?: string } | null)?.notice; // 上一頁做完的事，換頁後說一聲
  const project = query.data;

  if (query.error instanceof ApiFailure && query.error.status === 404) return <NotFoundPage />;

  // 首次讀取：外殼先出現，內容用骨架。
  const ctx = project ? { project, connection } : undefined;
  return (
    <AppShell
      project={{ name: project?.short_title ?? project?.title ?? "讀取中", statusLabel: project?.status_label }}
      nav={project ? buildNav(project, flow, pathname) : []}
      stages={project ? buildStages(project, pathname) : []}
      {...(saved && { saved })}
      cardFirst={cardFirst}
      aside={ctx && (typeof aside === "function" ? aside(ctx) : aside)}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "var(--pv-space-12)" }}>
        <h1>{title}</h1>
        {actions}
      </div>
      <CardJump />
      {notice && project?.phase !== "closed" && <Notice tone="info" title={notice} live="status" />}
      {query.isError && (
        <Notice tone="warn" title="讀不到專案" live="alert" actions={<Button small onClick={() => void query.refetch()}>再試一次</Button>} />
      )}
      {ctx ? (typeof children === "function" ? children(ctx) : children) : query.isPending && <Skeleton />}
    </AppShell>
  );
}
