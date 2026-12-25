// 內部 API：上傳的網站能不能讓 AI 直接改（backend → tester，契約 §3.1）。壓縮檔一律不可信；只在記憶體裡讀，不寫任何檔案。
import { unzipSync } from "fflate";
import type { Routes } from "../app.ts";
import { ApiError } from "../errors.ts";
import { sendInternalError } from "../internal/errors.ts";
import { decodeText, isBundledOutput, isFrameworkSource, type SupportReason } from "../revision/inspect.ts";

// 與上傳時的上限一致（契約 §2.1）。請求上限和 backend 讀回應的上限同為 40 MB。
const MAX_FILES = 2000, MAX_FILE_BYTES = 25_000_000, MAX_TOTAL_BYTES = 100_000_000, BODY_LIMIT = 40_000_000;
const isSafeName = (name: string): boolean => !/[\\:\x00-\x1f]/.test(name) && !name.split("/").some((part, i, all) => part === ".." || part === "." || (part === "" && i < all.length - 1));

/** 所有檔名，加上判斷要讀的文字檔（HTML 與 JavaScript）。大小以檔頭宣告值先擋，fflate 解出的量不會超過宣告值。 */
function readArchive(archive: string): { paths: string[]; texts: Map<string, string> } {
  const paths: string[] = [];
  let total = 0, refused = false;
  let files: Record<string, Uint8Array>;
  try {
    files = unzipSync(Buffer.from(archive, "base64"), {
      filter: ({ name, originalSize }) => {
        if (refused) return false;
        total += originalSize;
        refused = !isSafeName(name) || originalSize > MAX_FILE_BYTES || total > MAX_TOTAL_BYTES || paths.length >= MAX_FILES;
        if (refused || name.endsWith("/")) return false;
        paths.push(name);
        return /\.(html?|m?js)$/i.test(name);
      },
    });
  } catch (cause) { throw new ApiError("validation_failed", { cause }); }
  if (refused) throw new ApiError("validation_failed");
  const texts = new Map<string, string>();
  for (const [name, data] of Object.entries(files)) {
    const text = decodeText(data);
    if (text !== null) texts.set(name, text);
  }
  return { paths, texts };
}

export const internalFileRoutes: Routes = async (app) => {
  app.setErrorHandler(sendInternalError);

  app.post<{ Body: { archive: string; entryHtml: string } }>("/files/inspect", {
    bodyLimit: BODY_LIMIT,
    schema: { body: { $ref: "internal.schema.json#/$defs/inspectRequest" }, response: { 200: { $ref: "internal.schema.json#/$defs/inspectResponse" } } },
  }, async (request) => {
    const { paths, texts } = readArchive(request.body.archive), { entryHtml } = request.body;
    if (!paths.includes(entryHtml)) throw new ApiError("validation_failed");
    const reasons: SupportReason[] = paths.some(isFrameworkSource) ? ["framework_source"]
      : isBundledOutput(entryHtml, texts, new Set(paths)) ? ["bundled_output"] : [];
    return { support: { status: reasons.length ? "unsupported" : "supported", reasons } };
  });
};
