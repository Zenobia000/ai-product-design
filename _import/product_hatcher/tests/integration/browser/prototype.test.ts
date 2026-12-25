// 0→1 產出的原型（HashRouter）：由另一個服務提供，真的 Chromium 走完一個任務，確認換頁後的 # 有被記錄與判定。模型是本機假伺服器。
// 原型要先建置並開著（內容是 0→1 專案的 petsitting 範例），所以只在設定 UXT_PROTOTYPE_URL 時執行，例如 http://proto:4320/preview/petsitting/v1/。
// 設定 UXT_SHOTS 會把每一張截圖依順序存到那個資料夾。
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { afterAll, expect, test, vi } from "vitest";
import { createTaskBrowser } from "../../../src/server/browser/index.ts";
import { done, look, says, start, type Reply, type TaskChange, type Turn } from "../runs/helpers.ts";
import { noBrowsersLeft } from "./support.ts";

const START = process.env.UXT_PROTOTYPE_URL, GOAL = "替家裡的貓找保母並送出預約", LONG = 240_000;
afterAll(noBrowsersLeft, 120_000);

/** 找不到就先往下捲一段再找，和真人一樣；一直找不到才算失敗。 */
function find(t: Turn, kind: "press" | "field", label: RegExp, then: (elementId: string) => Reply): Reply {
  const found = t.elements.find((e) => (kind === "press" ? ["link", "button"].includes(e.role) : !["link", "button"].includes(e.role)) && label.test(e.visibleLabel ?? ""));
  return found ? then(found.elementId) : { name: "scroll", input: { elementId: null, direction: "down", amountPx: 600, reason: `找 ${label.source}` } };
}
const press = (label: RegExp) => (t: Turn) => find(t, "press", label, (elementId) => ({ name: "click", input: { elementId, x: null, y: null, clickCount: 1, reason: "往下一步" } }));
const fill = (label: RegExp, text: string) => (t: Turn) => find(t, "field", label, (elementId) => ({ name: "type_text", input: { elementId, text, credentialField: null, clearFirst: true, reason: "填寫預約" } }));
const choose = (label: RegExp, optionLabel: string) => (t: Turn) => find(t, "field", label, (elementId) => ({ name: "select_option", input: { elementId, optionLabel, reason: "填寫預約" } }));
/** 下拉選單要先點開，才能選。 */
const open = (label: RegExp) => (t: Turn) => find(t, "field", label, (elementId) => ({ name: "click", input: { elementId, x: null, y: null, clickCount: 1, reason: "點開選單" } }));
const go = (destination: "back" | "start_page") => (): Reply => ({ name: "navigate", input: { destination, reason: "回到前面" } });

test.skipIf(!START)("原型：找保母 → 送出預約 → 我的預約；每一頁的 # 都分開記錄，網址條件照 # 判定", { timeout: 600_000 }, async () => {
  const home = new URL(START!), task = (i: number, goal: string, expected: string): TaskChange =>
    ({ goal, startConditions: { startUrl: home.href, session: "fresh" }, successCriteria: [{ criterionId: `crt_${i}`, description: `走到 ${expected}`, check: "url_contains", expected }] as never });
  const steps = [() => look, press(/^找保母$/), go("back"), press(/^找保母$/), go("start_page"), press(/^找保母$/), press(/^貓$/), press(/王奶奶/), press(/預約這位保母/), fill(/名字/, "咪咪"), fill(/日期/, "2026-12-24"), open(/種類/), choose(/種類/, "貓"), press(/送出預約/)];
  const noCriteria = { criteria: [{ criterionId: "none", verdict: "uncertain", rationale: "沒有需要核對的條件。", quote: null, evidenceIds: [] }], blockedReason: null, blockedRationale: null, blockedEvidenceIds: [] };
  let next = 0, scrolls = 0;
  const t = await start(vi.fn<typeof createTaskBrowser>(), {
    open: createTaskBrowser, origin: home.origin, home: home.pathname, judge: () => says(noCriteria),
    tasks: [task(0, GOAL, "#/my-bookings"), task(1, "只看首頁就說完成（一）", "#/my-bookings"), task(2, "只看首頁就說完成（二）", "#/search")],
    decide(x) {
      if (x.persona !== "per_01") return () => {}; // 其餘人設走同一條路，不重複跑
      if (!x.goal.includes(GOAL)) return x.turn === 1 ? look : done;
      const reply = steps[next]?.(x) ?? done;
      if (typeof reply === "function" || reply.name !== "scroll") next++;
      else if (++scrolls > 6) throw new Error(`第 ${next + 1} 步找不到目標：${JSON.stringify(x.elements.map((e) => [e.role, e.visibleLabel]))}`);
      return reply;
    },
  });
  const runId = await t.create();
  await t.until(runId, (v) => v.progress.counts.finished >= 3 || !["pending", "running"].includes(v.run.status), LONG);
  await t.call("POST", `/runs/${runId}/stop`);
  await t.ended(runId, LONG);

  const report = (await t.call("GET", `/runs/${runId}/report`)).body, evidence: any[] = report.evidence;
  if (process.env.UXT_SHOTS) {
    mkdirSync(process.env.UXT_SHOTS, { recursive: true });
    evidence.forEach((e, i) => copyFileSync(join(t.data, "runs", runId, e.resourcePath), join(process.env.UXT_SHOTS!, `${String(i + 1).padStart(2, "0")}.png`)));
  }
  // 沒有走到就說完成的，不能算完成。
  expect(report.attempts.slice(0, 3).map((a: any) => a.outcome)).toEqual(["completed", "not_completed", "not_completed"]);
  expect(await t.violations(runId)).toEqual([]);
  const first = evidence.filter((e) => e.attemptId === report.attempts[0].attemptId), pages = first.map((e) => new URL(e.url).hash).filter((hash, i, all) => hash !== all[i - 1]);
  expect(pages).toEqual(["", "#/search", "", "#/search", "", "#/search", "#/sitter/3", "#/book?ref=3", "#/my-bookings"]);
  expect(first.at(-1).visibleText).toMatch(/預約：王奶奶／咪咪\s*2026-12-24/);
  // 不同 # 是不同畫面，不會併成同一組。
  const groups = new Map<string, Set<string>>();
  for (const e of first) groups.set(e.screenGroupId, (groups.get(e.screenGroupId) ?? new Set()).add(e.url));
  expect([...groups.values()].every((urls) => urls.size === 1)).toBe(true);
});
