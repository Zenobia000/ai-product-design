/** 0→1 專案（專案甲）的證據判定：證據判定是兩條路徑共用的畫面（12 號文件 §2.1）。
 *  驗：專案導覽只出現 0→1 有的項目、登錄對話框可用鍵盤開關且焦點歸還、axe 無違規。 */
import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";
import { expect, test } from "./fixtures";

async function expectNoAxeViolations(page: Page, label: string) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const summary = result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
  expect(summary, `axe（${label}）`).toEqual([]);
}

test("0→1 專案甲：證據判定與登錄對話框（鍵盤開關、焦點歸還、axe）", async ({ page }) => {
  await page.goto("/projects");
  await page.getByRole("link", { name: "證據判定：專案甲" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "證據判定：專案甲" })).toBeFocused();
  const nav = page.getByRole("navigation", { name: "專案功能" });
  await expect(nav.getByRole("list").getByRole("link")).toHaveText(["證據判定"]); // 0→1 沒有測試計畫與改版方案
  await expectNoAxeViolations(page, "T1（0→1）");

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
});
