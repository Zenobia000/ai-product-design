// 上傳網站的壓縮檔（zip 的 base64）。內容一律不可信；只在記憶體裡讀，不寫檔案。
import { crc32 } from "node:zlib";
import { unzipSync, zip } from "fflate";
import { isSafePath } from "../revision/scan.ts";
import { InternalError } from "./errors.ts";

// 與上傳時的上限一致（契約 §2.1）。
const MAX_FILES = 2000, MAX_FILE_BYTES = 25_000_000, MAX_TOTAL_BYTES = 100_000_000;
/** 請求上限和 backend 讀回應的上限同為 40 MB。 */
export const BODY_LIMIT = 40_000_000;
/** backend 讀到上限就會中斷，看起來像本服務沒有啟動；所以送出前先量。 */
export const fits = (response: object, limit = BODY_LIMIT): boolean => Buffer.byteLength(JSON.stringify(response)) <= limit;

/** 中央目錄裡每一筆宣告的 CRC32，順序和 fflate 讀到的相同。fflate 不核對它，內容比宣告長時會默默截短。 */
function checksums(zip: Buffer): number[] {
  const end = zip.lastIndexOf("PK\x05\x06", zip.length, "latin1"), found: number[] = [];
  if (end < 0) return found;
  for (let at = zip.readUInt32LE(end + 16); at + 46 <= zip.length && zip.readUInt32LE(at) === 0x02014b50; at += 46 + zip.readUInt16LE(at + 28) + zip.readUInt16LE(at + 30) + zip.readUInt16LE(at + 32)) found.push(zip.readUInt32LE(at + 16));
  return found;
}

/** 全部檔名，以及 keep 選到的內容。大小先看檔頭：沒壓縮的檔案實際會複製 size 個位元組，所以兩個大小都要計入，不一致就拒絕。解出的內容再核對 CRC32。 */
export function readArchive(archive: string, keep: (path: string) => boolean = () => true): { paths: string[]; files: Map<string, Uint8Array> } {
  const paths: string[] = [], wanted = new Map<string, { length: number; sum: number | undefined }>();
  let total = 0, index = 0, refused = false, content: Record<string, Uint8Array>;
  try {
    const zip = Buffer.from(archive, "base64"), expected = checksums(zip);
    content = unzipSync(zip, {
      filter: ({ name, size, originalSize, compression }) => {
        const sum = expected[index++];
        if (refused) return false;
        const folder = name.endsWith("/"), bytes = Math.max(size, originalSize);
        total += bytes;
        refused = !isSafePath(folder ? name.slice(0, -1) : name) || (compression === 0 && size !== originalSize) || bytes > MAX_FILE_BYTES || total > MAX_TOTAL_BYTES || paths.length >= MAX_FILES;
        if (refused || folder) return false;
        paths.push(name);
        if (!keep(name)) return false;
        wanted.set(name, { length: originalSize, sum });
        return true;
      },
    });
  } catch (cause) { throw new InternalError("validation_failed", cause); }
  const files = new Map(Object.entries(content));
  // 同名或只差大小寫的檔案，解壓縮後會互相蓋掉。
  if (refused || files.size !== wanted.size || [...files].some(([name, data]) => data.length !== wanted.get(name)?.length || crc32(data) !== wanted.get(name)?.sum) || new Set(paths.map((p) => p.toLowerCase())).size !== paths.length) throw new InternalError("validation_failed");
  return { paths, files };
}

export const writeArchive = (files: ReadonlyMap<string, Uint8Array>): Promise<string> => new Promise((resolve, reject) => {
  zip(Object.fromEntries(files), (error, data) => { if (error) reject(error); else resolve(Buffer.from(data).toString("base64")); });
});
