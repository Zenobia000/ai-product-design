/** S1 專案清單（entry-screens-spec §3 S1）。 */
import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import type { Project } from "../../../api/manual";
import { useAnnounce } from "../../../shared/announce";
import { LoadingRows, QueryError } from "../../../shared/components/Feedback";
import { COPY } from "../../../shared/copy";
import { CreateProjectDialog } from "../components/CreateProjectDialog";
import { PROJECT_COPY as C } from "../copy";
import { useProjects } from "../queries";

export function S1ProjectListPage() {
  const { data, isLoading, error, refetch } = useProjects();
  const [creating, setCreating] = useState(false);
  const routeFlash = (useLocation().state as { flash?: string } | null)?.flash ?? null;
  const [flash, setFlash] = useState<string | null>(routeFlash);
  const navigate = useNavigate();
  const { announce } = useAnnounce();

  function onCreated(project: Project) {
    setCreating(false);
    if (project.path === "one_to_hundred") {
      navigate(`/projects/${project.id}/plan`);
    } else {
      setFlash(C.zeroToOneNotYet);
      announce(C.zeroToOneNotYet);
    }
  }

  return (
    <>
      <div className="row">
        <h1>{C.listTitle}</h1>
        <button type="button" className="primary" onClick={() => setCreating(true)}>
          {C.create}
        </button>
      </div>
      {flash && (
        <div className={`banner ${routeFlash && flash === routeFlash ? "warn" : "ok"}`} role="status">
          {flash}
        </div>
      )}
      {isLoading && <LoadingRows label={C.loading} />}
      {error && <QueryError error={error} onRetry={() => refetch()} />}
      {data && data.length === 0 && (
        <div className="card">
          <p>{C.empty}</p>
        </div>
      )}
      {data && data.length > 0 && (
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }} aria-label={C.listTitle}>
          {data.map((p) => (
            <li key={p.id} className="card row">
              <div>
                <strong>{p.name}</strong> <span className="tag">{COPY.pathLabel[p.path]}</span>
              </div>
              {/* 可及名稱以可見文字開頭（WCAG 2.5.3），再補專案名稱讓清單中的連結可區分 */}
              {p.path === "one_to_hundred" ? (
                <Link to={`/projects/${p.id}/plan/view`} aria-label={`${C.openPlan}：${p.name}`}>
                  {C.openPlan}
                </Link>
              ) : (
                <Link to={`/projects/${p.id}/evidence`} aria-label={`${C.openEvidence}：${p.name}`}>
                  {C.openEvidence}
                </Link>
              )}
            </li>
          ))}
        </ul>
      )}
      {creating && <CreateProjectDialog onClose={() => setCreating(false)} onCreated={onCreated} />}
    </>
  );
}
