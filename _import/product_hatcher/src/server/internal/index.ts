// /internal 的服務：依部署設定組出測試執行、觀察與不可受測的位址。
import type { Config } from "../config.ts";
import { BrowserError, createTaskBrowser, hostPort, openAndObserve, openPreviewPage, underPrefix, type SessionOptions } from "../browser/index.ts";
import { sha256 } from "../../shared/derive.ts";
import type { ApplyRequest, ApplyResponse, ObserveRequest, ObserveResponse } from "../../shared/generated/internal.schema.d.ts";
import type { Storage } from "../storage/index.ts";
import { applyToArchive } from "./apply.ts";
import { createBackend } from "./backend.ts";
import { InternalError } from "./errors.ts";
import { createInternalRuns, type InternalRunsOptions } from "./runs.ts";

export type InternalServices = ReturnType<typeof createInternal>;
type Options = { config: Config; storage: Storage; onError: NonNullable<InternalRunsOptions["onError"]>; openBrowser?: InternalRunsOptions["openBrowser"] };

/** 產品自己的服務：即使列在 allowedOrigins 也不能測。只寫主機名稱的，擋它的每一個埠。 */
export function blockedTargets({ backendUrl, blockedHosts }: Pick<Config, "backendUrl" | "blockedHosts">): (url: string) => boolean {
  const all = new Set([hostPort(backendUrl), ...blockedHosts]);
  return (url) => { const full = hostPort(url); return all.has(full) || all.has(full.replace(/:\d+$/, "")); };
}

export function createInternal({ config, storage, onError, openBrowser }: Options) {
  const network: SessionOptions = { blockedPorts: [config.port], publicAssets: config.publicAssets, previewUpstream: config.previewUpstream }, isBlocked = blockedTargets(config);
  const redact = (text: string) => [config.internalToken, config.backendToken].reduce((t, secret) => t.replaceAll(secret, "[已遮蔽]"), text);
  const runs = createInternalRuns({
    storage, isBlocked, onError, redact, backend: createBackend({ url: config.backendUrl, token: config.backendToken }),
    openBrowser: openBrowser ?? ((options) => createTaskBrowser({ ...network, ...options } as Parameters<typeof createTaskBrowser>[0])),
  });
  /** 一次只做一份修改：每一頁要同時開兩個瀏覽器。 */
  let applying: Promise<unknown> = Promise.resolve();
  return {
    runs,
    apply(request: ApplyRequest, signal: AbortSignal): Promise<ApplyResponse> {
      const work = applying.then(() => { signal.throwIfAborted(); return applyToArchive(request, { signal, openPage: (url, options) => openPreviewPage(url, { ...options, blockedPorts: [config.port], publicAssets: config.publicAssets }) }); });
      applying = work.catch(() => {});
      return work;
    },
    async observe({ target, viewport }: ObserveRequest, signal: AbortSignal): Promise<ObserveResponse> {
      const allowed = target.allowedOrigins.map((o) => new URL(o).origin);
      if (!allowed.includes(new URL(target.startUrl).origin) || !underPrefix(target.startUrl, target.pathPrefix) || allowed.some(isBlocked)) throw new InternalError("validation_failed");
      const { access, title, observation, screenshot } = await openAndObserve(target.startUrl, { ...network, viewport, signal, origins: allowed }).catch((error: unknown) => {
        throw new InternalError(!(error instanceof BrowserError) ? "internal_error" : error.code === "url_not_allowed" ? "validation_failed" : "browser_crashed", error);
      });
      if (!observation || !screenshot || access.status === "unreachable") throw new InternalError("site_unreachable");
      return { pageTitle: title && redact(title).slice(0, 200), access: { status: access.status, message: access.message }, observation, screenshot: { mediaType: "image/png", sha256: sha256(screenshot), data: screenshot.toString("base64") } } as ObserveResponse;
    },
  };
}
