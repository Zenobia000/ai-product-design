/** 1→100 旅程（真後端，專案丙種子）：登錄真人證據 → 三題判定 → 提交改版方案 → PM 核可。
 *  判定值照種子與 demo 腳本：找不到入口＝支持、文案誤解＝反駁、流程過長＝證據不足。
 *  有資料的 T1、T3、R1、R2、R3 都跑 axe（WCAG 2.1 A／AA），違規必須為 0。 */
import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";
import { expect, test } from "./fixtures";

const PROJECT = "專案丙・訂閱流程改版";

async function expectNoAxeViolations(page: Page, label: string) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const summary = result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
  expect(summary, `axe（${label}）`).toEqual([]);
}

async function switchAccount(page: Page, user: string) {
  await page.getByRole("combobox", { name: /示範帳號/ }).selectOption(user);
  await expect(page).toHaveURL(/\/projects$/);
}

async function openEvidence(page: Page) {
  await page.goto("/projects");
  await page.getByRole("link", { name: `測試計畫：${PROJECT}` }).click();
  await page.getByRole("navigation", { name: "專案功能" }).getByRole("link", { name: "證據判定" }).click();
  await expect(page.getByRole("heading", { level: 1, name: `證據判定：${PROJECT}` })).toBeFocused();
}

async function judge(page: Page, title: string, verdict: string, reason: string, axeLabel?: string) {
  await page.getByRole("link", { name: `判定：${title}` }).click();
  await expect(page.getByRole("heading", { level: 1, name: `判定：${title}` })).toBeFocused();
  if (axeLabel) await expectNoAxeViolations(page, axeLabel);
  await page.getByLabel(verdict, { exact: true }).check();
  await page.getByLabel("理由").fill(reason);
  await page.getByRole("button", { name: "送出判定" }).click();
  await expect(page.locator(".banner", { hasText: `「${title}」已判定為${verdict}。` })).toBeVisible();
}

test("1→100：登錄證據、三題判定、提交改版方案、PM 核可（真後端）", async ({ page }) => {
  // ── TRIA：證據判定 ──
  await openEvidence(page);
  await expect(page.getByText("待判定 3・已判定 0")).toBeVisible();
  await expect(page.getByText("尚無真人證據，無法判定。")).toHaveCount(3);
  await expectNoAxeViolations(page, "T1 三個候選問題");

  // 沒有真人證據時判支持：前端擋下
  await page.getByRole("link", { name: "判定：找不到入口" }).click();
  await page.getByLabel("支持", { exact: true }).check();
  await page.getByLabel("理由").fill("x");
  await page.getByRole("button", { name: "送出判定" }).click();
  await expect(page.getByRole("alert")).toHaveText("需先連結可回查的真人觀察。");
  await expectNoAxeViolations(page, "T3 被擋");
  await page.getByRole("link", { name: "← 返回證據判定" }).click();

  // 登錄真人觀察：選第 1 輪後自動帶入測試計畫與原型 v3
  await page.getByRole("button", { name: "登錄真人觀察" }).click();
  const dialog = page.getByRole("dialog", { name: "登錄真人觀察" });
  await dialog.getByLabel("觀察內容（事實或原話）").fill("P1：在方案頁找了一分鐘才看到年繳選項");
  await dialog.getByLabel("測試輪次").selectOption({ label: "第 1 輪" });
  await expect(dialog.getByLabel("研究問題或任務（測試計畫）")).not.toHaveValue("");
  await expect(dialog.getByLabel("產品版本（選填）")).toHaveValue(/@3$/);
  await dialog.getByLabel("同意或授權範圍").selectOption("限內部研究使用（假資料）");
  await dialog.getByLabel("審核人").selectOption("alice");
  await dialog.getByLabel("找不到入口").check();
  await expectNoAxeViolations(page, "T2 填好");
  await dialog.getByRole("button", { name: "儲存" }).click();
  await expect(page.locator(".banner", { hasText: "已登錄真人觀察。" })).toBeVisible();
  await expect(page.getByText("「P1：在方案頁找了一分鐘才看到年繳選項」")).toBeVisible();
  await expect(page.getByText("連結問題：找不到入口")).toBeVisible();

  // 三題判定（種子值）
  await judge(page, "找不到入口", "支持", "P1 花一分鐘才找到入口", "T3 有真人證據");
  await judge(page, "文案誤解", "反駁", "誤解來自價格單位，不是方案文案");
  await judge(page, "流程過長", "證據不足", "只有一位，且原因不明");
  await expect(page.getByText("流程跑完但未達標（PARTIAL）：以下問題仍為證據不足——流程過長。")).toBeVisible();
  await expect(page.getByText(/alice・/).first()).toBeVisible();
  await expectNoAxeViolations(page, "T1 三題已判定");

  // ── REDS：改版方案（bob 提交、alice 以 PM 核可）──
  await switchAccount(page, "bob");
  await page.getByRole("link", { name: `測試計畫：${PROJECT}` }).click();
  await page.getByRole("navigation", { name: "專案功能" }).getByRole("link", { name: "改版方案" }).click();
  await expect(page.getByRole("link", { name: /提交改版方案/ })).toHaveCount(1);
  await expect(page.getByText("判定為反駁，不需改版")).toBeVisible();
  await expect(page.getByText("證據不足，先補真人觀察")).toBeVisible();
  await expectNoAxeViolations(page, "R1 判定結果");

  await page.getByRole("link", { name: "提交改版方案：找不到入口" }).click();
  await expect(page.getByText("「P1：在方案頁找了一分鐘才看到年繳選項」")).toBeVisible();
  await page.getByRole("button", { name: "提交" }).click();
  await expect(page.getByRole("alert")).toContainText("還有必填欄位：改動內容、預期改善、新版原型名稱、新版原型連結。");
  await expectNoAxeViolations(page, "R2 必填錯誤");
  await page.getByLabel("改動內容").fill("方案頁頂端加入年繳／月繳切換");
  await page.getByLabel("預期改善").fill("受測者 30 秒內找到年繳入口");
  await page.getByLabel("新版原型名稱").fill("訂閱流程原型 v5（改版）");
  await page.getByLabel("新版原型連結").fill("https://demo.example/subscribe/v5");
  await page.getByRole("button", { name: "提交" }).click();

  await expect(page.locator(".banner", { hasText: "已提交改版方案 v1，等待 PM 核可。" })).toBeVisible();
  await expect(page.getByText("待 PM 核可", { exact: true })).toBeVisible();
  await expect(page.getByText("否：需 PM 核可最新版本")).toBeVisible();
  await expectNoAxeViolations(page, "R3 待核可");
  const proposalUrl = page.url();

  await switchAccount(page, "alice");
  await page.goto(proposalUrl);
  await page.getByRole("button", { name: "核可這個版本（v1）" }).click();
  await expect(page.locator(".banner", { hasText: "已核可 v1，可以進入複測。尚不代表問題已改善。" })).toBeVisible();
  const record = page.locator("#approval-record");
  await expect(record).toBeFocused();
  await expect(record).toContainText("alice");
  await expect(record).toContainText("核可");
  await expect(page.getByText("已核可・待複測", { exact: true })).toBeVisible();
  await expectNoAxeViolations(page, "R3 已核可");

  // 他案 carol：方案網址也被擋
  await switchAccount(page, "carol");
  await page.goto(proposalUrl);
  await expect(page.getByRole("alert")).toHaveText(/找不到這個專案，或你不是這個專案的成員。/);
  await expectNoAxeViolations(page, "R3 他案");
});
