/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const backend = process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // /api 由 dev server 轉給後端，後端不必開 CORS。只綁本機（沒有登入）。
  // 原型不走代理：和前端同源的話，原型裡的程式能讀寫所有專案。iframe 一律用後端給的完整 preview_url。
  // 上傳的網站與原型在別的來源，不可以把主畫面嵌進去騙點擊
  server: { host: "127.0.0.1", port: 5173, strictPort: true, proxy: { "/api": backend }, headers: { "Content-Security-Policy": "frame-ancestors 'self'" } },
  test: {
    environment: "jsdom",
    testTimeout: 15_000,
    environmentOptions: { jsdom: { url: "http://localhost/" } },
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    css: { modules: { classNameStrategy: "non-scoped" } },
  },
});
