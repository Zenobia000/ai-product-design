// 把已確認的修改套在副本、做靜態檢查並截前後圖（契約 §3.1）。zip 進、zip 出；檔案只放在暫存資料夾，做完就刪。
// 檢查沒過是正常結果（failed）；只有請求不對、瀏覽器或磁碟壞掉才是錯誤碼。
import { mkdir, mkdtemp, realpath, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { formatPatch, OMIT_HEADERS, structuredPatch } from "diff";
import { applyFiles, hashJson, sha256 } from "../../shared/derive.ts";
import type { ApplyRequest, ApplyResponse, Image } from "../../shared/generated/internal.schema.d.ts";
import type { FileEdits } from "../../shared/generated/model-outputs.schema.d.ts";
import { comparePages, launchProblems, selectPages, type Visitor } from "../revision/compare.ts";
import { applyEdits, RevisionFailure, type Edited, type PlanItem } from "../revision/edits.ts";
import { decodeText, isBundledOutput, isEditable, isFrameworkSource, missingReferences, syntaxErrors } from "../revision/inspect.ts";
import { createPreview, encodePath } from "../revision/preview.ts";
import { scan, type Root } from "../revision/scan.ts";
import type { OpenPreviewPage } from "../revision/wiring.ts";
import { readArchive, writeArchive } from "./archive.ts";
import { InternalError } from "./errors.ts";

type Check = ApplyResponse["checks"][number];
type Files = ReadonlyMap<string, Uint8Array>;
type Options = { openPage: OpenPreviewPage; signal: AbortSignal; pageTimeoutMs?: number };

const NAMES = ["syntax", "resources", "launch", "original_unchanged", "within_scope"] as const;
/** 預覽限制要用正式網址比對；這條路徑不回報預覽限制，所以給一個不存在的網址。 */
const NO_SITE = "http://site.invalid/";
const image = (png: Buffer): Image => ({ mediaType: "image/png", sha256: sha256(png), data: png.toString("base64") });
const check = (name: Check["name"], problems: readonly string[], passed: string): Check =>
  ({ name, status: problems.length ? "failed" : "passed", message: (problems.slice(0, 10).join("；") || passed).slice(0, 4000) });
const failed = (files: ApplyResponse["files"], checks: Check[]): ApplyResponse => ({ status: "failed", archive: null, files, checks, comparisons: [], omittedPages: [] } as ApplyResponse);

async function unpack(files: Files, dir: string): Promise<Root> {
  for (const [path, data] of files) {
    const target = join(dir, path);
    await mkdir(dirname(target), { recursive: true });
    await writeFile(target, data, { flag: "wx" });
  }
  return { dir, only: null };
}
async function manifestOf(root: Root) {
  const state = await scan(root);
  if (state.status !== "ok") throw new InternalError("storage_failed");
  return state;
}

/**
 * 請求只有修改內容，沒有計畫：能改哪些檔案、項目寫了什麼，由 backend 在送出前核對。
 * 這裡只確認每一筆都找得到唯一的位置，而且沒有加入原本檔案裡沒有的外部主機。
 */
function edit(edits: ApplyRequest["edits"], texts: ReadonlyMap<string, string>): Map<string, Edited> {
  const byItem = new Map<string, Set<string>>();
  for (const { planItemId, path } of edits) byItem.set(planItemId, (byItem.get(planItemId) ?? new Set()).add(path));
  const items = [...byItem].map(([planItemId, files]) => ({ planItemId, files: [...files], purpose: planItemId, approach: "", expectedEffect: "", tradeoffs: "" }) as unknown as PlanItem);
  const targets = new Map([...new Set(edits.map((e) => e.path))].map((path) => {
    const text = texts.get(path);
    if (text === undefined) throw new RevisionFailure("check_failed", `無法修改 ${path}：檔案不存在，或不是 UTF-8 文字。`);
    return [path, text] as const;
  }));
  const edited = applyEdits(items, targets, edits as unknown as FileEdits["edits"]);
  if (edited.size > 200) throw new RevisionFailure("check_failed", "一次修改的檔案太多。");
  return edited;
}

export async function applyToArchive({ archive, entryHtml, edits }: ApplyRequest, options: Options): Promise<ApplyResponse> {
  const { files, paths } = readArchive(archive), all = new Set(paths);
  const before = new Map([...files].flatMap(([path, data]) => { const text = isEditable(path) ? decodeText(data) : null; return text === null ? [] : [[path, text] as const]; }));
  if (!all.has(entryHtml)) throw new InternalError("validation_failed");
  if (paths.some(isFrameworkSource) || isBundledOutput(entryHtml, before, all)) throw new InternalError("source_unsupported");

  let edited: Map<string, Edited>;
  try { edited = edit(edits, before); } catch (error) {
    if (!(error instanceof RevisionFailure)) throw error;
    return failed([], NAMES.map((name) => (name === "within_scope" ? check(name, [error.message], "") : { name, status: "skipped", message: "沒有套用任何修改，所以沒有檢查。" })));
  }

  const home = await realpath(await mkdtemp(join(tmpdir(), "uxt-apply-"))), preview = createPreview({ before: 0, after: 0 });
  try {
    const after: Files = new Map([...files, ...[...edited].map(([path, { text }]) => [path, Buffer.from(text, "utf8")] as const)]);
    return await produce({ entryHtml, files, after, before, edited, all, home, preview }, options);
  } catch (error) {
    options.signal.throwIfAborted();
    throw error instanceof Error && !(error instanceof InternalError) && typeof (error as NodeJS.ErrnoException).code === "string" ? new InternalError("storage_failed", error) : error;
  } finally {
    await preview.close();
    await rm(home, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }).catch(() => {}); // 防毒軟體可能還開著檔案；留在暫存資料夾，不影響結果
  }
}

type Work = { entryHtml: string; files: Files; after: Files; before: ReadonlyMap<string, string>; edited: Map<string, Edited>; all: ReadonlySet<string>; home: string; preview: ReturnType<typeof createPreview> };

async function produce({ entryHtml, files, after, before, edited, all, home, preview }: Work, { openPage, signal, pageTimeoutMs }: Options): Promise<ApplyResponse> {
  const original = await unpack(files, join(home, "before")), copy = await unpack(after, join(home, "after"));
  const [first, changedTo] = [await manifestOf(original), await manifestOf(copy)];
  const hashes = new Map(first.manifest.map((f) => [f.path, f.sha256]));
  const changed = [...edited].sort(([a], [b]) => (a < b ? -1 : 1)).map(([path, { text, planItemIds }]) => {
    const data = Buffer.from(text, "utf8"), patch = formatPatch(structuredPatch(path, path, before.get(path)!, text, undefined, undefined, { context: 3 }), OMIT_HEADERS);
    return { path, change: "modified" as const, beforeSha256: hashes.get(path) ?? sha256(Buffer.from(files.get(path)!)), afterSha256: sha256(data), afterByteLength: data.length, planItemIds, unifiedDiff: `--- a/${path}\n+++ b/${path}\n${patch}` };
  }) as unknown as ApplyResponse["files"];

  await preview.start();
  preview.mount("before", { root: original, manifest: first.manifest });
  preview.mount("after", { root: copy, manifest: changedTo.manifest });
  const visitor: Visitor = { open: openPage, signal, url: (side, page) => `${preview.origin(side)}/${encodePath(page)}`, ...(pageTimeoutMs !== undefined && { timeoutMs: pageTimeoutMs }) };
  const texts = new Map([...before, ...[...edited].map(([path, { text }]) => [path, text] as const)]), { pages, omittedPages } = selectPages(entryHtml, texts, all, changed);

  const broken = [...edited].filter(([path, { text }]) => syntaxErrors(path, text) > syntaxErrors(path, before.get(path)!)).map(([path]) => `${path} 修改後的語法錯誤比修改前多`);
  const missingBefore = missingReferences(before, all), missing = [...missingReferences(texts, all)].filter((x) => !missingBefore.has(x)).map((x) => `找不到引用的檔案：${x}`);
  const launch = await launchProblems(visitor, pages);
  signal.throwIfAborted();
  /** 網頁只能讀預覽，碰不到檔案；重算雜湊是確認這件事，也確認只動了要改的檔案。 */
  const intact = async () => {
    const expected = hashJson(applyFiles(first.manifest, changed));
    return { original: (await manifestOf(original)).sha256 === first.sha256, copy: (await manifestOf(copy)).sha256 === expected };
  };
  const state = await intact();
  const checks = [
    check("syntax", broken, "語法錯誤沒有增加。"), check("resources", missing, "沒有新的失效引用。"), check("launch", launch, "預覽可以開啟，沒有新的程式錯誤。"),
    check("original_unchanged", state.original ? [] : ["原始檔在修改期間被改變。"], "原始檔沒有改變。"), check("within_scope", state.copy ? [] : ["副本中有不屬於這次修改的改變。"], "只改了這次修改列出的檔案。"),
  ];
  if (checks.some((c) => c.status === "failed")) return failed(changed, checks);

  const shots = new Map<string, Buffer>();
  const compared = await comparePages(visitor, pages, texts, NO_SITE, async (id, side, png) => { shots.set(`${id}-${side}`, png); });
  signal.throwIfAborted();
  const last = await intact();
  if (!last.original || !last.copy) throw new InternalError("internal_error");
  const comparisons = compared.map(({ comparisonId, pagePath, role, visualChange }) => {
    const shot = (side: string) => { const png = shots.get(`${comparisonId}-${side}`); return png ? image(png) : null; };
    return { pagePath, role, visualChange, before: shot("before"), after: shot("after") };
  });
  return { status: "ready", archive: await writeArchive(after), files: changed, checks, comparisons, omittedPages } as ApplyResponse;
}

/** backend 讀到上限就會中斷，看起來像本服務沒有啟動；所以先量好。前後對照圖通常最大，先不附圖，網站本身仍放不下才算失敗。 */
export function withinLimit(response: ApplyResponse, limit: number): ApplyResponse {
  const fits = (x: ApplyResponse) => Buffer.byteLength(JSON.stringify(x)) <= limit;
  if (fits(response)) return response;
  const plain = { ...response, comparisons: response.comparisons.map((c) => ({ ...c, before: null, after: null })) } as ApplyResponse;
  if (!fits(plain)) throw new InternalError("result_too_large");
  return plain;
}
