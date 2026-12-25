import { zipSync, strToU8 } from "fflate";
import { afterEach, beforeEach, expect, test } from "vitest";
import { buildApp } from "../../../src/server/app.ts";
import { loadConfig } from "../../../src/server/config.ts";
import { withinLimit } from "../../../src/server/internal/apply.ts";
import { readArchive, writeArchive } from "../../../src/server/internal/archive.ts";
import { validator } from "../../../src/shared/contracts.ts";
import type { ApplyResponse } from "../../../src/shared/generated/internal.schema.d.ts";
import { AUTH } from "../../fixtures/tokens.ts";
import { tempDir } from "./helpers.ts";

const config = loadConfig(), HEADERS = { ...AUTH, host: `127.0.0.1:${config.port}` };
const isError = validator("internal.schema.json#/$defs/error");
let app: Awaited<ReturnType<typeof buildApp>>;
// 各測試檔同時執行，共用同一個資料夾會搶鎖。
beforeEach(async () => { app = await buildApp({ config: { ...config, dataDir: tempDir() } }); });
afterEach(async () => { await app.close(); });

const archive = (files: Record<string, string>) => Buffer.from(zipSync(Object.fromEntries(Object.entries(files).map(([k, v]) => [k, strToU8(v)])))).toString("base64");
const inspect = (files: Record<string, string>, headers: Record<string, string> = HEADERS, entryHtml = "index.html") =>
  app.inject({ method: "POST", url: "/internal/files/inspect", headers, payload: { archive: archive(files), entryHtml } });
const page = "<!doctype html><body><h1>訂閱</h1><script src='app.js'></script></body>";

test.each([
  ["手寫的靜態網頁", { "index.html": page, "app.js": "1" }, []],
  ["框架原始碼", { "index.html": page, "src/App.jsx": "x" }, ["framework_source"]],
  ["編譯後的檔案", { "index.html": "<!doctype html><body><div id=root></div><script src='assets/index-AbC12345.js'></script></body>", "assets/index-AbC12345.js": "1" }, ["bundled_output"]],
])("%s", async (_, files, reasons) => {
  const response = await inspect(files);
  expect(response.statusCode).toBe(200);
  expect(response.json()).toEqual({ support: { status: reasons.length ? "unsupported" : "supported", reasons } });
});

test("超過 1 MB 的壓縮檔收得下", async () => {
  const noise = Array.from({ length: 60_000 }, () => crypto.randomUUID()).join("");
  expect((await inspect({ "index.html": page, "data.txt": noise })).statusCode).toBe(200);
});

test.each([
  ["上層路徑", { "../x.js": "1", "index.html": page }],
  ["絕對路徑", { "/etc/x.js": "1", "index.html": page }],
  ["反斜線", { "a\\x.js": "1", "index.html": page }],
  ["檔案太多", Object.fromEntries([["index.html", page], ...Array.from({ length: 2000 }, (_, i) => [`${i}.txt`, ""])])],
  ["沒有入口", { "other.html": page }],
])("拒絕：%s", async (_, files) => {
  const response = await inspect(files);
  expect(response.statusCode).toBe(422);
  expect(isError(response.json()), response.body).toBe(true);
});

test("不是壓縮檔、缺欄位、沒有 token、帶 Origin", async () => {
  const bad = await app.inject({ method: "POST", url: "/internal/files/inspect", headers: HEADERS, payload: { archive: Buffer.from("nope").toString("base64"), entryHtml: "index.html" } });
  const empty = await app.inject({ method: "POST", url: "/internal/files/inspect", headers: HEADERS, payload: {} });
  const anonymous = await inspect({ "index.html": page }, { host: HEADERS.host });
  const browser = await inspect({ "index.html": page }, { ...HEADERS, origin: "http://evil.example" });
  expect([bad, empty, anonymous, browser].map((r) => r.statusCode)).toEqual([422, 422, 401, 403]);
  for (const response of [bad, empty, anonymous, browser]) expect(isError(response.json()), response.body).toBe(true);
});

// ---- 套用修改：沒有開瀏覽器就能決定的情形；其餘在 internal/apply/browser.test.ts ----
const apply = (files: Record<string, string>, edits: object[], entryHtml = "index.html") => app.inject({ method: "POST", url: "/internal/files/apply", headers: HEADERS, payload: { archive: archive(files), entryHtml, edits } });
const change = (oldText: string, newText: string, path = "index.html") => ({ planItemId: "pit_01", path, oldText, newText });

test.each([
  ["找不到要改的內容", [change("沒有這段", "x")], "找不到"],
  ["出現不只一次", [change("<", "x")], "不只一次"],
  ["沒有這個檔案", [change("a", "b", "other.js")], "檔案不存在"],
  ["加入原本沒有的外部主機", [change("訂閱", "<img src='https://evil.example/x.png'>")], "外部網址"],
  ["改了等於沒改", [change("訂閱", "訂閱")], "無法安全完成"],
])("套用失敗是正常結果：%s", async (_, edits, message) => {
  const response = await apply({ "index.html": page, "app.js": "1" }, edits), body = response.json();
  expect(response.statusCode, response.body).toBe(200);
  expect(body).toMatchObject({ status: "failed", archive: null, files: [], comparisons: [] });
  expect(body.checks.filter((c: { status: string }) => c.status === "failed")).toEqual([{ name: "within_scope", status: "failed", message: expect.stringContaining(message) }]);
});

test.each([
  ["框架原始碼", { "index.html": page, "src/App.jsx": "x" }, "source_unsupported"],
  ["入口不存在", { "other.html": page }, "validation_failed"],
  ["Windows 裝置名稱", { "index.html": page, "con.js": "1" }, "validation_failed"],
  ["只差大小寫的檔名", { "index.html": page, "A.js": "1", "a.js": "2" }, "validation_failed"],
])("不接受這份檔案：%s", async (_, files, code) => {
  const response = await apply(files, [change("訂閱", "立即訂閱")]);
  expect([response.statusCode, response.json().error.code]).toEqual([422, code]);
  expect(isError(response.json())).toBe(true);
});

test("特殊檔名 __proto__ 當成一般檔案，讀進來再寫出去不會少", async () => {
  // 一般工具做不出這種檔名，所以直接改壓縮檔裡的名稱。
  const crafted = Buffer.from(Buffer.from(archive({ "index.html": page, "aaprotoaa": "1" }), "base64").toString("latin1").replaceAll("aaprotoaa", "__proto__"), "latin1").toString("base64");
  const { files } = readArchive(crafted), again = readArchive(await writeArchive(files));
  expect(again.paths).toEqual(["index.html", "__proto__"]);
  expect(Buffer.from(again.files.get("__proto__")!).toString()).toBe("1");
});

/** 改掉中央目錄裡宣告的原始大小（每一筆都改）。 */
function lie(files: Record<string, string>, level: 0 | 6, declared: (real: number) => number): string {
  const zip = Buffer.from(zipSync(Object.fromEntries(Object.entries(files).map(([k, v]) => [k, strToU8(v)])), { level }));
  for (let at = zip.indexOf("PK\x01\x02", 0, "latin1"); at >= 0; at = zip.indexOf("PK\x01\x02", at + 4, "latin1")) zip.writeUInt32LE(declared(zip.readUInt32LE(at + 24)), at + 24);
  return zip.toString("base64");
}
test.each([["沒壓縮、宣告 0", 0, () => 0], ["沒壓縮、宣告較大", 0, (n: number) => n + 1], ["有壓縮、宣告較大", 6, (n: number) => n + 100], ["有壓縮、宣告較小", 6, (n: number) => n - 5]] as const)("壓縮檔的兩個大小對不上就拒絕：%s", (_, level, declared) => {
  const files = { "index.html": page, "app.js": "let a = 1;".repeat(200) };
  expect(readArchive(lie(files, level, (n) => n)).files.size).toBe(2);
  expect(() => readArchive(lie(files, level, declared))).toThrow(expect.objectContaining({ code: "validation_failed" }));
});

test("回應太大：先拿掉前後對照圖，仍放不下才回 result_too_large", () => {
  const shot = { mediaType: "image/png", sha256: "0".repeat(64), data: "A".repeat(5000) };
  const response = { status: "ready", archive: "B".repeat(1000), files: [], checks: [], omittedPages: [], comparisons: [{ pagePath: "index.html", role: "changed", visualChange: "changed", before: shot, after: shot }] } as unknown as ApplyResponse;
  const size = (x: object) => Buffer.byteLength(JSON.stringify(x));
  expect(withinLimit(response, size(response))).toBe(response);
  const smaller = withinLimit(response, size(response) - 1);
  expect(smaller).toMatchObject({ imagesOmitted: "too_large", archive: response.archive, comparisons: [{ pagePath: "index.html", before: null, after: null }] });
  expect(() => withinLimit(response, size(smaller) - 1)).toThrow(expect.objectContaining({ code: "result_too_large" }));
});
