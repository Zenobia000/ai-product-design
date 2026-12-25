import { expect, test } from "vitest";
import { screenScale } from "./fitScreen";

test("設計稿寬度與更窄的畫面不縮放", () => {
  expect(screenScale(1440, 1440, 900)).toBe(1);
  expect(screenScale(390, 390, 844)).toBe(1);
  expect(screenScale(1366, 1366, 768)).toBe(1);
});

test("寬螢幕放大到設計稿的比例，矮視窗少放一點", () => {
  expect(screenScale(1920, 1920, 950)).toBe(1.33);
  expect(screenScale(1920, 1920, 816)).toBe(1.2);
  expect(screenScale(5120, 5120, 2800)).toBe(2);
});

test("使用者自己放大瀏覽器時，我們不抵銷，也不會把版面擠成窄版", () => {
  expect(screenScale(1920, 1745, 816)).toBe(1.2);      // Ctrl＋ 110%
  expect(screenScale(1920, 960, 449)).toBe(1);         // Ctrl＋ 200%
  expect(screenScale(1920, 1300, 950)).toBeLessThanOrEqual(1300 / 1280 + 0.005);      // 旁邊開著開發者工具
});
