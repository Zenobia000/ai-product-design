/** 畫面檢查：Vite dev server＋MSW 假資料，用本機已安裝的 Chrome。 */
import { defineConfig } from "@playwright/test";

const PORT = 5174;

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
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
