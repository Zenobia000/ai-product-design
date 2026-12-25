import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { PAGES } from "./pages";

// 1024×768 另外跑一次：高度較矮時才會出現「可捲動但鍵盤到不了」的區域
for (const viewport of [{ width: 1440, height: 900 }, { width: 1024, height: 768 }]) {
  for (const path of PAGES) {
    test(`axe 0 違規 ${viewport.width}：${path}`, async ({ page }, info) => {
      await page.setViewportSize(viewport);
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expect(page.getByRole("status").filter({ hasText: "讀取中" })).toHaveCount(0);
      await page.waitForLoadState("networkidle");
      const result = await new AxeBuilder({ page }).analyze();
      expect(result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(", ")}`)).toEqual([]);
      await page.screenshot({ path: info.outputPath(`${viewport.width}.png`), fullPage: true });
    });
  }
}
