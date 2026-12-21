/** E2E（docs/12_frontend_architecture.md §7）。
 *  每次執行起一個全新的記憶體版後端（8010）與 Vite dev server（5174），資料互不干擾。
 *  瀏覽器用本機已安裝的 Chrome（channel: chrome），不另外下載。
 *  後端需先建好 venv：見 12 號文件 §9.2。 */
import { defineConfig } from "@playwright/test";

const API_PORT = 8010;
const WEB_PORT = 5174;
const python = process.platform === "win32" ? ".venv\\Scripts\\python" : ".venv/bin/python";

export default defineConfig({
  testDir: "./e2e",
  timeout: 60_000,
  fullyParallel: false,
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: `http://127.0.0.1:${WEB_PORT}`,
    channel: "chrome",
    headless: true,
    locale: "zh-TW",
    trace: "retain-on-failure",
  },
  // 所有 spec 共用同一個記憶體後端：AI 引導的測試會在專案丙新增證據，排在主旅程之後跑
  projects: [
    { name: "journeys", testIgnore: /guide\.spec\.ts/ },
    { name: "guide", testMatch: /guide\.spec\.ts/, dependencies: ["journeys"] },
  ],
  webServer: [
    {
      command: `${python} -m uvicorn insightdock.main:app --port ${API_PORT}`,
      cwd: "../backend",
      url: `http://127.0.0.1:${API_PORT}/demo/accounts`,
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      command: `npx vite --port ${WEB_PORT} --strictPort --host 127.0.0.1`,
      url: `http://127.0.0.1:${WEB_PORT}`,
      env: { INSIGHTDOCK_API: `http://127.0.0.1:${API_PORT}` },
      reuseExistingServer: false,
      timeout: 60_000,
    },
  ],
});
