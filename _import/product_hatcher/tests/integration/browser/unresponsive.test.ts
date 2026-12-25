// 網站沒有回應，和本程式停住、網頁卡死、瀏覽器當掉要分得清楚。會讓整個程式停住，所以獨立一個檔案。
import { afterAll, beforeAll, expect, test } from "vitest";
import { createTaskBrowser } from "../../../src/server/browser/index.ts";
import { noBrowsersLeft, ownBrowsers, serve } from "./support.ts";
import { audit, begin, LIMITS } from "./task-support.ts";

let site: Awaited<ReturnType<typeof serve>>;
beforeAll(async () => {
  site = await serve((req, res) => {
    const send = () => { res.setHeader("content-type", "text/html; charset=utf-8"); res.setHeader("set-cookie", "seen=1"); res.end(`<title>站</title><p>${req.headers.cookie ? "又見面了" : "首頁"}</p>
      <p><a href="/hang">不會回應</a></p><p><a href="/slow">慢慢來</a></p><p><a href="/hang" onclick="setTimeout(()=>{for(;;);},300)">卡死</a></p>`); };
    if (req.url === "/hang") return;
    if (req.url === "/slow") return void setTimeout(send, 1000);
    send();
  });
});
afterAll(async () => { await site.close(); await noBrowsersLeft(); }, 120_000);

const QUICK = { ...LIMITS, actionTimeoutMs: 3000, navigationTimeoutMs: 3000 };
const freeze = (ms: number) => { const end = performance.now() + ms; while (performance.now() < end); };
const UNREACHABLE = { stopReason: "site_unreachable", action: { status: "failed", error: { code: "navigation_failed" } } };
const recorder = (onSend: () => void) => ({ evidence: async () => {}, action: async ({ status }: { status: string }) => { if (status === "in_progress") onSend(); } });

test("等回應時本程式停住 6 秒：不怪網站，恢復後照常換頁", { timeout: 120_000 }, async () => {
  const browser = await createTaskBrowser({ limits: QUICK });
  try {
    const t = await begin(browser, { startUrl: `${site.origin}/`, recorder: recorder(() => { setTimeout(() => freeze(6000), 400); }) });
    expect(await t.click("慢慢來")).toMatchObject({ stopReason: null, action: { status: "succeeded", urlAfter: `${site.origin}/slow` }, evidence: { visibleText: expect.stringContaining("又見面了") } });
    audit(expect, t);
  } finally { await browser.close(); }
});

test("網站沒有回應、網頁也卡死，之後看不到畫面：仍記為網站沒有回應；下一個任務照常進行，登入狀態還在", { timeout: 180_000 }, async () => {
  const browser = await createTaskBrowser({ limits: QUICK });
  try {
    const t = await begin(browser, { startUrl: `${site.origin}/` });
    expect(await t.click("卡死")).toMatchObject({ ...UNREACHABLE, evidence: null });
    audit(expect, t);
    const next = await begin(browser, { startUrl: `${site.origin}/` });
    expect(next.started).toMatchObject({ stopReason: null, evidence: { visibleText: expect.stringContaining("又見面了") } });
    expect(await next.click("不會回應")).toMatchObject({ ...UNREACHABLE, evidence: { visibleText: expect.stringContaining("又見面了") } });
    audit(expect, next);
  } finally { await browser.close(); }
});

test("判定網站沒有回應之後瀏覽器當掉：改記為瀏覽器當掉", { timeout: 120_000 }, async () => {
  const browser = await createTaskBrowser({ limits: QUICK });
  try {
    const t = await begin(browser, { startUrl: `${site.origin}/`, recorder: recorder(() => {
      setTimeout(async () => { for (const p of await ownBrowsers()) if (p.type === "browser") process.kill(p.pid); }, 8000);
    }) });
    expect(await t.click("卡死")).toMatchObject({ stopReason: "browser_crashed", evidence: null, action: { status: "unknown", error: { code: "browser_error" } } });
    audit(expect, t);
  } finally { await browser.close(); }
});
