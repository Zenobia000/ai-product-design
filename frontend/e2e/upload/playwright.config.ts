/** P12 接真後端（上傳的檢查、解壓、版本是真的；代理用假的，不呼叫模型、不需要金鑰）。
 * 執行：INSIGHTDOCK_PYTHON=<裝好 idea2poc 後端相依的 python> npx playwright test -c e2e/upload/playwright.config.ts
 * 只綁 127.0.0.1，用自己的埠與暫存資料目錄。
 * 後端已另外跑在 127.0.0.1:8765（例如容器）時設 INSIGHTDOCK_BACKEND_EXTERNAL=1；
 * 那個後端要自己設 IDEA2POC_ALLOWED_ORIGINS=http://127.0.0.1:5185（只在測試時設，預設清單不放寬）。 */
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { defineConfig } from "@playwright/test";

const WEB = 5185;
const API = 8765;
const data = mkdtempSync(join(tmpdir(), "insightdock-upload-"));
const backend = resolve(import.meta.dirname, "../../../_import/idea2poc");

export default defineConfig({
  testDir: ".",
  testMatch: "*.flow.ts",
  timeout: 60_000,
  workers: 1,
  reporter: [["list"]],
  outputDir: join(data, "results"),
  use: { baseURL: `http://127.0.0.1:${WEB}`, channel: "chrome", headless: true, locale: "zh-TW", viewport: { width: 1440, height: 900 } },
  webServer: [
    ...(process.env.INSIGHTDOCK_BACKEND_EXTERNAL ? [] : [{
      command: `"${process.env.INSIGHTDOCK_PYTHON ?? "python"}" -m uvicorn backend.app.main:app --host 127.0.0.1 --port ${API}`,
      cwd: backend,
      url: `http://127.0.0.1:${API}/api/upload-limits`,
      env: {
        PYTHONPATH: backend,
        IDEA2POC_AGENTS: "fake",
        IDEA2POC_ALLOWED_ORIGINS: `http://127.0.0.1:${WEB}`,
        IDEA2POC_DB: join(data, "app.db"),
        UPLOADS_DIR: join(data, "uploads"),
        POC_VERSIONS_DIR: join(data, "versions"),
        ACCEPTANCE_OUT_DIR: join(data, "acceptance"),
      },
      reuseExistingServer: false,
    }]),
    {
      command: `npx vite --port ${WEB} --strictPort`,
      cwd: resolve(import.meta.dirname, "../.."),
      url: `http://127.0.0.1:${WEB}`,
      env: { INSIGHTDOCK_API: `http://127.0.0.1:${API}` },
      reuseExistingServer: false,
    },
  ],
});
