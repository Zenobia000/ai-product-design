/** 錯誤、無權限、載入的共用呈現。文案取自 shared/copy.ts。 */
import { Link } from "react-router-dom";
import { ApiError } from "../../api/errors";
import { COPY } from "../copy";

export function NoAccess() {
  return (
    <div className="banner err" role="alert">
      <p style={{ margin: 0 }}>{COPY.noAccess}</p>
      <p style={{ margin: "8px 0 0" }}>
        <Link to="/projects">{COPY.backToProjects}</Link>
      </p>
    </div>
  );
}

/** 查詢失敗：無權限走 NoAccess，其他給原因與重試。 */
export function QueryError({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  if (error instanceof ApiError && error.isNoAccess) return <NoAccess />;
  const message = error instanceof ApiError ? error.message : COPY.unknownError;
  return (
    <div className="banner err" role="alert">
      {COPY.loadFailed(message)}{" "}
      {onRetry && (
        <button type="button" onClick={onRetry}>
          {COPY.retry}
        </button>
      )}
    </div>
  );
}

export function LoadingRows({ label, rows = 3 }: { label: string; rows?: number }) {
  return (
    <div aria-busy="true" aria-label={label}>
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="skeleton" />
      ))}
    </div>
  );
}

/** 任一查詢回「無權限／不存在」（404）時，整頁只顯示一個無權限訊息。
 *  避免多個查詢同時失敗時各自顯示一個 role="alert"（他案存取的競態）。 */
export function isNoAccess(...errors: unknown[]): boolean {
  return errors.some((e) => e instanceof ApiError && e.isNoAccess);
}
