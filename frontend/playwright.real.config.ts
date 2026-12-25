/** 整條 0→1 流程接真後端（假模型）。先啟動後端，再 `npm run e2e:real`。INSIGHTDOCK_API 預設 http://127.0.0.1:18000。 */
import { defineConfig } from "@playwright/test";

const PORT = 5175;

export default defineConfig({
  testDir: "./e2e-real",
  timeout: 300_000,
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
