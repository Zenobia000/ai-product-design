/** 整條 0→1 流程接真後端（假模型）。先啟動後端，再 `npm run e2e:real`。INSIGHTDOCK_API 預設 http://127.0.0.1:18000。 */
import { defineConfig } from "@playwright/test";

// 後端預設只接受 127.0.0.1:5173 的來源
const PORT = Number(process.env.E2E_REAL_PORT ?? 5173); // 5173 被展示環境佔用時改用別的埠；後端的 IDEA2POC_ALLOWED_ORIGINS 要跟著改

export default defineConfig({
  testDir: "./e2e-real",
  timeout: 600_000,
  expect: { timeout: 60_000 },
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`, channel: "chrome", headless: true, locale: "zh-TW",
    viewport: { width: 1440, height: 900 }, trace: "retain-on-failure", actionTimeout: 60_000,
  },
  webServer: {
    command: `npx vite --port ${PORT} --strictPort`,
    url: `http://127.0.0.1:${PORT}`,
    env: { INSIGHTDOCK_API: process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:18000" },
    reuseExistingServer: false,
  },
});
