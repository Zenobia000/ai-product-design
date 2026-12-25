/** 循環測試：不開 MSW。假後端由測試攔截 /api；設了 E2E_PROJECT 就直接打真後端（位址用 INSIGHTDOCK_API）。 */
import { fileURLToPath } from "node:url";
import { defineConfig } from "@playwright/test";

const PORT = Number(process.env.E2E_LOOPS_PORT ?? 5176); // 多個工作目錄同時跑時，用 E2E_LOOPS_PORT 錯開
const real = Boolean(process.env.E2E_PROJECT);

export default defineConfig({
  testDir: ".",
  testMatch: "*.flow.ts",
  timeout: real ? 60 * 60_000 : 45_000,
  fullyParallel: !real,
  workers: real ? 1 : 4,
  reporter: [["list"]],
  use: { baseURL: `http://127.0.0.1:${PORT}`, channel: "chrome", headless: true, locale: "zh-TW", viewport: { width: 1440, height: 900 }, actionTimeout: 10_000 },
  webServer: {
    command: `npx vite --port ${PORT} --strictPort`,
    cwd: fileURLToPath(new URL("../..", import.meta.url)),
    url: `http://127.0.0.1:${PORT}`,
    env: { VITE_API_MOCK: "" },
    reuseExistingServer: false,
  },
});
