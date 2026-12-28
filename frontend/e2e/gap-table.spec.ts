/** P07 競品比較表：競品多、名稱長時，字不能被擠成一字一行，整頁也不能橫向捲動。 */
import { expect, test } from "@playwright/test";

for (const [name, path] of [["4 家", "/projects/real-expert_decide/discovery/gap"], ["5 家長名稱", "/projects/demo-gap/discovery/gap"]] as const) {
  for (const width of [390, 1024, 1440, 1920]) {
    test(`競品比較表 ${name} ${width}：字不擠成直排`, async ({ page }, info) => {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(path);
      const box = page.getByRole("region", { name: "競品比較表" });
      await expect(box).toBeVisible();
      const narrow = await box.evaluate((el) => [...el.querySelectorAll<HTMLElement>("th, td")].flatMap((cell) => {
        const range = document.createRange();
        range.selectNodeContents(cell);
        const size = parseFloat(getComputedStyle(cell).fontSize);
        const text = cell.textContent ?? "";
        return range.getBoundingClientRect().width < Math.min(text.length, 4) * size * 0.6 || (cell.tagName === "TD" && range.getClientRects().length > 1) ? [text] : [];
      }));
      expect(narrow).toEqual([]);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
      const over = await box.evaluate((el) => el.scrollWidth > el.clientWidth + 1);
      await expect(page.getByText("左右滑動看其他競品")).toHaveCount(over ? 1 : 0);
      if (over) {
        await box.evaluate((el) => { el.scrollLeft = el.scrollWidth; });
        const [first, frame] = [await box.getByRole("rowheader").first().boundingBox(), await box.boundingBox()];
        expect(Math.abs(first!.x - frame!.x)).toBeLessThanOrEqual(3);
      }
      await box.screenshot({ path: info.outputPath("table.png") });
    });
  }
}
