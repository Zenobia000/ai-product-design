/** 「先前的修正沒有保留」提示在兩種寬度下看得到、不溢出。 */
import { expect, test } from "@playwright/test";

const CASES = [
  ["P18 只有沒保留", "/projects/demo-lost/iteration/revisions/2"],
  ["P18 兩種並列", "/projects/demo-lost-both/iteration/revisions/2"],
  ["P18 已結案", "/projects/demo-lost-closed/iteration/revisions/2"],
  ["P11", "/projects/demo-lost-trial/discovery/prototype"],
] as const;

for (const [name, path] of CASES) {
  for (const width of [1440, 1920]) {
    test(`${name} ${width}：提示在第一個畫面，頁面沒有橫向溢出`, async ({ page }, info) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(path);
      await expect(page.getByRole("heading", { name: /先前的 \d 項修正沒有保留/ })).toBeInViewport();
      expect(await page.locator("main").evaluate((el) => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(0);
      await page.screenshot({ path: info.outputPath("lost.png") });
    });
  }
}
