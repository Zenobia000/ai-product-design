/** 主欄裡不能有「有內容但高度是 0 或被裁掉」的區塊（單元測試量不到版面）。 */
import { expect, test } from "@playwright/test";
import { PAGES } from "./pages";

for (const viewport of [{ width: 1440, height: 900 }, { width: 1024, height: 768 }]) {
  for (const path of PAGES) {
    test(`版面沒有壓扁的區塊 ${viewport.width}：${path}`, async ({ page }) => {
      await page.setViewportSize(viewport);
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expect(page.getByRole("status").filter({ hasText: "讀取中" })).toHaveCount(0);
      await page.waitForLoadState("networkidle", { timeout: 10_000 }).catch(() => {}); // 只是多等一下；上面已確認內容讀完，機器忙時網路可能一直不安靜
      const crushed = await page.evaluate(() => [...document.querySelectorAll<HTMLElement>("main *")].flatMap((el) => {
        const style = getComputedStyle(el);
        // 收合中的 details、只給讀屏軟體的 1px 元素本來就看不到
        if (el.closest("details:not([open]) > :not(summary)") || style.position === "absolute" || style.display === "none") return [];
        if (el.clientWidth <= 1 || el.scrollHeight <= el.clientHeight + 1) return [];
        const flat = el.clientHeight === 0 && style.display !== "inline";
        const cut = el.parentElement?.tagName === "MAIN" && style.overflowY !== "visible";
        return flat || cut ? [`${el.tagName.toLowerCase()}.${el.className} 內容 ${el.scrollHeight}px，只露出 ${el.clientHeight}px`] : [];
      }));
      expect(crushed).toEqual([]);
    });
  }
}
