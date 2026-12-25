/** 畫面檢查：Vite dev server＋MSW 假資料，用本機已安裝的 Chrome。 */
import { defineConfig } from "@playwright/test";

const PORT = Number(process.env.E2E_PORT ?? 5174); // 多個工作目錄同時跑時，用 E2E_PORT 錯開

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  expect: { timeout: 15_000 }, // 第一頁要等 Vite 冷啟動，機器忙時超過預設的 5 秒
  workers: 1,
  reporter: [["list"]],
  use: { baseURL: `http://127.0.0.1:${PORT}`, channel: "chrome", headless: true, locale: "zh-TW", viewport: { width: 1440, height: 900 } },
  webServer: {
    command: `npx vite --port ${PORT} --strictPort`,
    url: `http://127.0.0.1:${PORT}`,
    env: { VITE_API_MOCK: "1" },
    reuseExistingServer: false,
  },
});
