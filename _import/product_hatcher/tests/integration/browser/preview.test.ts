// 修改前後的預覽截圖，使用真正的 Chromium 與臨時埠。
import { afterAll, beforeAll, expect, test, vi } from "vitest";
import { openPreviewPage, PreviewPageError, type PreviewPage } from "../../../src/server/browser/index.ts";
import { publish } from "../../fixtures/public-net.ts";
import { colorBox, decodePng, serve } from "./support.ts";

vi.mock("node:dns/promises", async (real) => (await import("../../fixtures/public-net.ts")).fakeDns(await real()));
vi.mock("node:net", async (real) => (await import("../../fixtures/public-net.ts")).fakeNet(await real()));

type Server = Awaited<ReturnType<typeof serve>>;
let site: Server, twin: Server, other: Server, blocked: Server, outside: string[] = [], forbidden = 0;
const html = (body: string) => `<!doctype html><meta charset="utf-8"><style>body{margin:0;font:16px sans-serif}@keyframes m{to{margin-left:500px}}</style>${body}`;
const pages = (): Record<string, string> => ({
  "/": html(`<h1>首頁</h1><div style="width:50px;height:50px;background:#00f;animation:m 3s linear infinite"></div><input autofocus><div style="position:absolute;top:900px;left:0;width:100px;height:100px;background:#f00"></div><div style="height:2000px"></div>`),
  "/leave": html(`<script>location.href="${other.origin}/gone"</script>`),
  "/leave-later": html(`<p>稍後離開</p><script>onscroll=()=>{location.href="${other.origin}/gone"}</script><div style="height:3000px"></div>`),
  "/twin": html(`<script>location.href="${blocked.origin}/"</script>`),
  "/requests": html(`<img src="${other.origin}/pixel"><img src="/missing.png"><script>
    fetch("${other.origin}/write",{method:"POST",mode:"no-cors",body:"x"}).catch(()=>{});navigator.sendBeacon("${other.origin}/beacon","x");fetch("${other.origin}/read",{mode:"no-cors"}).catch(()=>{});
    fetch("${blocked.origin}/api",{mode:"no-cors"}).catch(()=>{});fetch("/ok").catch(()=>{});try{new WebSocket("${other.origin.replace("http", "ws")}/socket")}catch{}</script>`),
  "/errors": html(`<p>內容</p><script>setTimeout(()=>{throw new Error("第一個錯誤")},10);Promise.reject(new Error("第二個錯誤"))</script><script>不存在的函式()</script>`),
  "/ok": "ok",
});
const handler: Parameters<typeof serve>[0] = (req, res) => {
  if (req.url === "/hang") return;
  const page = pages()[req.url!];
  res.setHeader("content-type", "text/html; charset=utf-8");
  if (page === undefined) res.statusCode = 404;
  res.end(page ?? "沒有");
};
beforeAll(async () => {
  other = await serve((req, res) => { outside.push(`${req.method} ${req.url}`); res.end("x"); });
  other.origin = publish("other.test", other.port);
  blocked = await serve((_, res) => { forbidden++; res.end("x"); });
  [site, twin] = await Promise.all([serve(handler), serve(handler)]);
});
afterAll(() => Promise.all([site, twin, other, blocked].map((s) => s?.close())));
async function visit<T>(url: string, work: (page: PreviewPage) => Promise<T>, options: { publicAssets?: boolean } = {}): Promise<T> {
  const page = await openPreviewPage(url, { signal: new AbortController().signal, blockedPorts: [blocked.port], ...options });
  try { return await work(page); } finally { await page.close(); }
}
const reason = (work: Promise<unknown>) => work.then(() => "沒有失敗", (e: unknown) => (e instanceof PreviewPageError ? e.reason : String(e)));

test("前後截圖一致：動畫與游標不造成差異；捲動位置正確", { timeout: 240_000 }, async () => {
  const shots = (origin: string) => visit(origin, async (page) => { expect(page.maxScrollY).toBeGreaterThan(1100); return [await page.screenshot(0), await page.screenshot(800), await page.screenshot(0)]; });
  const before = await shots(site.origin), after = await shots(twin.origin);
  expect(before[0]!.equals(before[2]!)).toBe(true);
  expect(before.map((b, i) => b.equals(after[i]!))).toEqual([true, true, true]);
  const png = decodePng(before[1]!);
  expect([png.width, png.height]).toEqual([1280, 800]);
  expect(colorBox(png, [255, 0, 0])).toEqual({ x: 0, y: 100, width: 100, height: 100 });
});

test("離開預覽就停止，不會連到外部網站或被封鎖的埠", { timeout: 240_000 }, async () => {
  outside = [];
  forbidden = 0;
  expect(await reason(visit(`${site.origin}/leave`, async () => {}))).toBe("left_preview");
  expect(await reason(visit(`${site.origin}/twin`, async () => {}))).toBe("left_preview");
  expect(await reason(visit(`${site.origin}/leave-later`, (page) => page.screenshot(800)))).toBe("left_preview");
  expect([outside, forbidden]).toEqual([[], 0]);
});

test("外部只能讀取圖片、樣式、字型與程式檔；失敗與被擋的請求都有紀錄；記下程式錯誤", { timeout: 240_000 }, async () => {
  outside = [];
  forbidden = 0;
  const seen = await visit(`${site.origin}/requests`, async (page) => {
    await expect.poll(() => page.requests().length, { timeout: 10_000 }).toBeGreaterThanOrEqual(9);
    return page.requests().map((r) => `${r.outcome} ${r.resourceType} ${new URL(r.url).pathname}`);
  });
  for (const line of ["ok document /requests", "ok image /pixel", "failed image /missing.png", "blocked xhr /write", "blocked ping /beacon", "blocked xhr /read", "blocked xhr /api", "ok fetch /ok", "blocked websocket /socket"]) expect(seen).toContain(line);
  expect(seen).toHaveLength(9);
  expect(outside.sort()).toEqual(["GET /pixel"]);
  expect(forbidden).toBe(0);
  const errors = await visit(`${site.origin}/errors`, async (page) => { await page.screenshot(0); return page.errors().join("\n"); });
  for (const text of ["第一個錯誤", "第二個錯誤", "不存在的函式"]) expect(errors).toContain(text);
});

test("設定成完全不連公開網路時，圖片也不連，並記為被擋下", { timeout: 240_000 }, async () => {
  outside = [];
  const image = () => visit(`${site.origin}/requests`, async (page) => {
    const found = () => page.requests().filter((r) => new URL(r.url).pathname === "/pixel").map((r) => r.outcome);
    await expect.poll(found, { timeout: 10_000 }).toHaveLength(1);
    return found();
  }, { publicAssets: false });
  expect(await image()).toEqual(["blocked"]);
  expect(outside).toEqual([]);
});

test("打不開、不允許的位址與取消", { timeout: 240_000 }, async () => {
  expect(await reason(visit(`${site.origin}/nothing`, async () => {}))).toBe("load_failed");
  await expect(openPreviewPage(`${site.origin}/hang`, { signal: new AbortController().signal, navigationTimeoutMs: 1500 })).rejects.toMatchObject({ reason: "capture_timeout" });
  for (const url of ["http://127.0.0.1:4310/", blocked.origin, "http://localhost:4312/", "https://example.com/"]) expect(await reason(visit(url, async () => {})), url).toBe("load_failed");
  await expect(openPreviewPage(site.origin, { signal: AbortSignal.abort(new Error("停止")) })).rejects.toThrow("停止");
});
