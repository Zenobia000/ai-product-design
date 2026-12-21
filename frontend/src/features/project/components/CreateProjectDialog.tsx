/** S2 建立專案對話框（entry-screens-spec §3 S2）。
 *  建立按鈕在名稱與路徑都有值前停用；送出中停用；失敗時保留輸入；冪等鍵在對話框開啟時產生。 */
import { useState, type FormEvent } from "react";
import { ApiError } from "../../../api/errors";
import type { Project, ProjectPath } from "../../../api/manual";
import { Dialog } from "../../../shared/components/Dialog";
import { useIdempotencyKey } from "../../../shared/useIdempotencyKey";
import { PROJECT_COPY as C } from "../copy";
import { useCreateProject } from "../queries";

export function CreateProjectDialog({
  onClose,
  onCreated,
}: {
  onClose: () => void;
  onCreated: (project: Project) => void;
}) {
  const [name, setName] = useState("");
  const [path, setPath] = useState<ProjectPath | null>(null);
  const [key] = useIdempotencyKey();
  const create = useCreateProject();
  const ready = name.trim() !== "" && path !== null;

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!ready || create.isPending) return;
    try {
      const project = await create.mutateAsync({ name: name.trim(), path: path!, idempotencyKey: key });
      onCreated(project);
    } catch {
      /* 錯誤顯示在下方；保留輸入，重試沿用同一把鍵 */
    }
  }

  const err = create.error instanceof ApiError ? create.error.message : create.error ? "發生錯誤" : null;

  return (
    <Dialog title={C.dialogTitle} onClose={onClose} initialFocusId="project-name">
      <form onSubmit={submit} noValidate>
        {err && (
          <div className="banner err" role="alert">
            {C.createFailed(err)}
          </div>
        )}
        <div className="field">
          <label htmlFor="project-name">{C.name}</label>
          <input id="project-name" type="text" autoComplete="off" value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <fieldset>
          <legend style={{ fontWeight: 600 }}>{C.pathQuestion}</legend>
          {(
            [
              ["zero_to_one", C.pathZero],
              ["one_to_hundred", C.pathHundred],
            ] as const
          ).map(([value, label]) => (
            <label key={value} className="card" style={{ display: "block", marginBottom: 8 }}>
              <input
                type="radio"
                name="project-path"
                value={value}
                checked={path === value}
                onChange={() => setPath(value)}
              />{" "}
              {label}
            </label>
          ))}
        </fieldset>
        <div className="actions">
          <button type="submit" className="primary" disabled={!ready || create.isPending}>
            {create.isPending ? C.submitting : C.submit}
          </button>
          <button type="button" onClick={onClose}>
            {C.cancel}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
