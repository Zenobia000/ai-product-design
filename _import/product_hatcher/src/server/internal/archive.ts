// 上傳網站的壓縮檔（zip 的 base64）。內容一律不可信；只在記憶體裡讀，不寫檔案。
import { unzipSync, zip } from "fflate";
import { isSafePath } from "../revision/scan.ts";
import { InternalError } from "./errors.ts";

// 與上傳時的上限一致（契約 §2.1）。
const MAX_FILES = 2000, MAX_FILE_BYTES = 25_000_000, MAX_TOTAL_BYTES = 100_000_000;
/** 請求上限和 backend 讀回應的上限同為 40 MB。 */
export const BODY_LIMIT = 40_000_000;

/** 全部檔名，以及 keep 選到的內容。大小以檔頭宣告值先擋，fflate 解出的量不會超過宣告值。 */
export function readArchive(archive: string, keep: (path: string) => boolean = () => true): { paths: string[]; files: Map<string, Uint8Array> } {
  const paths: string[] = [], wanted: string[] = [];
  let total = 0, refused = false, content: Record<string, Uint8Array>;
  try {
    content = unzipSync(Buffer.from(archive, "base64"), {
      filter: ({ name, originalSize }) => {
        if (refused) return false;
        const folder = name.endsWith("/");
        total += originalSize;
        refused = !isSafePath(folder ? name.slice(0, -1) : name) || originalSize > MAX_FILE_BYTES || total > MAX_TOTAL_BYTES || paths.length >= MAX_FILES;
        if (refused || folder) return false;
        paths.push(name);
        if (!keep(name)) return false;
        wanted.push(name);
        return true;
      },
    });
  } catch (cause) { throw new InternalError("validation_failed", cause); }
  const files = new Map(Object.entries(content));
  // 同名或只差大小寫的檔案，解壓縮後會互相蓋掉。
  if (refused || files.size !== wanted.length || new Set(paths.map((p) => p.toLowerCase())).size !== paths.length) throw new InternalError("validation_failed");
  return { paths, files };
}

export const writeArchive = (files: ReadonlyMap<string, Uint8Array>): Promise<string> => new Promise((resolve, reject) => {
  zip(Object.fromEntries(files), (error, data) => { if (error) reject(error); else resolve(Buffer.from(data).toString("base64")); });
});
