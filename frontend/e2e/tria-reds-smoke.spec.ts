/** T50 第一段：證據判定與改版方案畫面的 axe 與鍵盤煙霧測試（真後端）。
 *  整合版的記憶體後端沒有候選問題種子、也還沒有輪次列表端點（T39c），所以這裡只驗空狀態與對話框。
 *  完整旅程（專案丙：登錄證據 → 判定 → 提交方案 → 核可）待第五次整合後補（PM 2026-12-21 選 (a)）。 */
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

async function expectNoAxeViolations(page: Page, label: string) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const summary = result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
  expect(summary, `axe（${label}）`).toEqual([]);
}

test("證據判定與改版方案：空狀態、登錄對話框無 axe 違規，對話框可用鍵盤開關", async ({ page }) => {
  await page.goto("/projects");
  await page.getByRole("link", { name: /測試計畫：專案甲/ }).click();
  await page.getByRole("navigation", { name: "專案功能" }).getByRole("link", { name: "證據判定" }).click();
  await expect(page.getByRole("heading", { level: 1, name: /證據判定：專案甲/ })).toBeFocused();
  await expect(page.getByText(/還沒有候選問題/)).toBeVisible();
  await expectNoAxeViolations(page, "T1 空狀態");

  const open = page.getByRole("button", { name: "登錄真人觀察" });
  await open.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", { name: "登錄真人觀察" });
  await expect(dialog.getByLabel("觀察內容（事實或原話）")).toBeFocused();
  await expectNoAxeViolations(page, "T2 對話框");
  await dialog.getByRole("button", { name: "儲存" }).click();
  await expect(dialog.getByRole("alert")).toContainText("還有必填欄位");
  await expect(dialog.getByLabel("觀察內容（事實或原話）")).toBeFocused();
  await expectNoAxeViolations(page, "T2 必填錯誤");
  await page.keyboard.press("Escape");
  await expect(dialog).toHaveCount(0);
  await expect(open).toBeFocused();

  await page.getByRole("navigation", { name: "專案功能" }).getByRole("link", { name: "改版方案" }).click();
  await expect(page.getByRole("heading", { level: 1, name: /改版方案：專案甲/ })).toBeFocused();
  await expectNoAxeViolations(page, "R1 空狀態");
});
