import { zipSync, strToU8 } from "fflate";
import { afterEach, beforeEach, expect, test } from "vitest";
import { buildApp } from "../../../src/server/app.ts";
import { loadConfig } from "../../../src/server/config.ts";
import { validator } from "../../../src/shared/contracts.ts";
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
