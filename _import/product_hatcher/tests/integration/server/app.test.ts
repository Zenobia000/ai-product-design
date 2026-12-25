import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { buildApp } from "../../../src/server/app.ts";
import { loadConfig } from "../../../src/server/config.ts";
import { ApiError } from "../../../src/server/errors.ts";
import { validator } from "../../../src/shared/contracts.ts";

const config = loadConfig(), HOST = `127.0.0.1:${config.port}`, FAKE_KEY = "fake-key-for-tests-0123456789";
const WRITE = { host: HOST, origin: `http://${HOST}`, "x-uxt-request": "1" };
const isError = validator("error.schema.json");

let app: Awaited<ReturnType<typeof buildApp>>, log: string[], webRoot: string;
beforeEach(async () => {
  log = [];
  webRoot = mkdtempSync(join(tmpdir(), "uxt-web-"));
  writeFileSync(join(webRoot, "index.html"), "<title>home</title>");
  mkdirSync(join(webRoot, "assets"));
  writeFileSync(join(webRoot, "assets", "a.js"), "1");
  app = await buildApp({ config, webRoot, logStream: { write: (line) => { log.push(line); } } });
  // 只供測試的端點：骨架還沒有會改變資料的真實端點。
  app.post("/test/key", { schema: { body: { $ref: "api.schema.json#/$defs/setApiKeyRequest" } } }, async () => ({ ok: true }));
  app.get("/test/bad-response", { schema: { response: { 200: { $ref: "api.schema.json#/$defs/settings" } } } }, async () => ({ apiKey: FAKE_KEY }));
  app.get("/test/crash", async () => { throw new Error(`secret ${FAKE_KEY}\n at C:\\private`); });
  app.get("/test/entries", async () => { throw new ApiError("entry_html_required", { entryCandidates: ["a.html", "b.html"] }); });
});
afterEach(async () => { vi.unstubAllEnvs(); await app.close(); rmSync(webRoot, { recursive: true, force: true }); });

const expectError = (response: { statusCode: number; json(): any }, status: number, code: string) => {
  expect(response.statusCode).toBe(status);
  const body = response.json();
  expect(isError(body), JSON.stringify(isError.errors)).toBe(true);
  expect(body.error.code).toBe(code);
  return body.error;
};

test("測試使用暫存資料夾，不是正式資料位置", () => {
  for (const dir of [config.dataDir, config.secretsDir]) expect(dir).toContain("uxt-test-");
  const local = resolve("/L"), home = join(local, "ux-agent-tester"), defaults = loadConfig({ LOCALAPPDATA: local });
  expect(defaults).toMatchObject({ host: "127.0.0.1", port: 4310, dataDir: join(home, "data"), secretsDir: join(home, "secrets") });
  expect(() => loadConfig({ UXT_PORT: "abc" })).toThrow();
});

test("GET /settings 符合契約，只回狀態，不回金鑰", async () => {
  vi.stubEnv("ANTHROPIC_API_KEY", "");
  const without = await app.inject({ url: "/api/v1/settings", headers: { host: HOST } });
  expect(without.statusCode).toBe(200);
  expect(without.json()).toMatchObject({ apiKeyConfigured: false, apiKeySource: null });
  vi.stubEnv("ANTHROPIC_API_KEY", FAKE_KEY);
  const withKey = await app.inject({ url: "/api/v1/settings", headers: { host: `localhost:${config.port}` } });
  expect(withKey.json()).toMatchObject({ apiKeyConfigured: true, apiKeySource: "environment" });
  expect(validator("api.schema.json#/$defs/settings")(withKey.json())).toBe(true);
  expect(withKey.body + log.join("")).not.toContain(FAKE_KEY);
});

test.each(["evil.example", `evil.example:${config.port}`, "127.0.0.1", "127.0.0.1:1", `0.0.0.0:${config.port}`])("Host 為 %s 時拒絕 API 與首頁", async (host) => {
  for (const url of ["/api/v1/settings", "/"]) expectError(await app.inject({ url, headers: { host } }), 403, "request_not_allowed");
});

test("開放給其他容器時：只接受列出的主機名稱，來源檢查不變", async () => {
  const dir = mkdtempSync(join(tmpdir(), "uxt-host-")), env = { UXT_DATA_DIR: join(dir, "data"), UXT_SECRETS_DIR: join(dir, "secrets"), UXT_HOST: "0.0.0.0" };
  for (const names of [undefined, "", " , ", "*", "http://tester", "tester/", "a b", "tester:x"]) expect(() => loadConfig({ ...env, UXT_ALLOWED_HOSTS: names }), names).toThrow("UXT_ALLOWED_HOSTS");
  for (const host of ["tester", "::", "0.0.0.0:4310"]) expect(() => loadConfig({ ...env, UXT_HOST: host, UXT_ALLOWED_HOSTS: "tester" }), host).toThrow("UXT_HOST");
  const other = await buildApp({ config: { ...loadConfig({ ...env, UXT_ALLOWED_HOSTS: "Tester, proxy.internal:8080" }), port: 4999 }, webRoot });
  try {
    const get = async (host: string) => (await other.inject({ url: "/api/v1/projects", headers: { host } })).statusCode;
    for (const host of ["tester:4999", "TESTER:4999", "proxy.internal:8080", "127.0.0.1:4999", "localhost:4999"]) expect(await get(host), host).toBe(200);
    for (const host of ["tester", "tester:80", "proxy.internal:4999", "proxy.internal", "0.0.0.0:4999", "evil.example:4999", "x.tester:4999"]) expect(await get(host), host).toBe(403);
    const post = async (headers: Record<string, string>) => (await other.inject({ method: "POST", url: "/api/v1/projects", headers: { host: "tester:4999", "x-uxt-request": "1", ...headers }, payload: {} })).statusCode;
    expect(await post({ origin: "http://tester:4999" })).toBe(400); // 通過來源檢查，才會走到內容檢查
    for (const origin of ["http://127.0.0.1:4999", "http://proxy.internal:8080", "http://tester", "null"]) expect(await post({ origin }), origin).toBe(403);
    expect(await post({})).toBe(403);
  } finally { await other.close(); rmSync(dir, { recursive: true, force: true }); }
});

test("會改變資料的請求必須有相同來源與標頭", async () => {
  const send = (headers: Record<string, string>) => app.inject({ method: "POST", url: "/test/key", headers, payload: { apiKey: FAKE_KEY } });
  expect((await send(WRITE)).statusCode).toBe(200);
  const { origin, "x-uxt-request": _, ...hostOnly } = WRITE;
  for (const headers of [
    hostOnly, { ...hostOnly, origin }, { ...hostOnly, "x-uxt-request": "1" }, { ...WRITE, "x-uxt-request": "0" },
    { ...WRITE, origin: "https://evil.example" }, { ...WRITE, origin: "null" }, { ...WRITE, origin: `http://localhost:${config.port}` }, { ...WRITE, origin: "http://127.0.0.1:4312" },
  ]) expectError(await send(headers), 403, "request_not_allowed");
  for (const method of ["PUT", "PATCH", "DELETE", "OPTIONS"] as const) expectError(await app.inject({ method, url: "/api/v1/settings", headers: hostOnly }), 403, "request_not_allowed");
});

test("內容不符合契約時回 validation_failed，並指出欄位", async () => {
  const send = (payload: string) => app.inject({ method: "POST", url: "/test/key", headers: { ...WRITE, "content-type": "application/json" }, payload });
  expect(expectError(await send("{}"), 400, "validation_failed").details).toEqual([{ path: "/apiKey", message: "缺少必填欄位。" }]);
  const extra = await send(JSON.stringify({ apiKey: FAKE_KEY, [FAKE_KEY]: 1 }));
  expect(expectError(extra, 400, "validation_failed").details).toHaveLength(1);
  expectError(await send(`{"apiKey":"${FAKE_KEY}`), 400, "validation_failed");
  expect(extra.body + log.join("")).not.toContain(FAKE_KEY);
});

test("未預期的錯誤與不合契約的回應不洩漏內容", async () => {
  for (const url of ["/test/crash", "/test/bad-response"]) {
    const response = await app.inject({ url, headers: { host: HOST } });
    expectError(response, 500, "internal_error");
    expect(response.body).not.toContain(FAKE_KEY);
  }
  expect(log.join("")).toContain("internal_error");
  expect(log.join("")).not.toContain(FAKE_KEY);
  expect(log.join("")).not.toContain("private");
});

test("多個入口頁的錯誤帶候選清單", async () => {
  expect(expectError(await app.inject({ url: "/test/entries", headers: { host: HOST } }), 422, "entry_html_required").entryCandidates).toEqual(["a.html", "b.html"]);
});

test("首頁、靜態檔與找不到的路徑", async () => {
  const get = (url: string) => app.inject({ url, headers: { host: HOST } });
  for (const url of ["/", "/projects/prj_1?tab=1"]) expect((await get(url)).body).toBe("<title>home</title>");
  expect((await get("/assets/a.js")).body).toBe("1");
  for (const url of ["/assets/none.js", "/api/v1/runs/run_1", "/api/v1/none?key=private-query", "/..%2f..%2fpackage.json"]) expectError(await get(url), 404, "not_found");
  expect(log.join("")).not.toContain("private-query");
});
