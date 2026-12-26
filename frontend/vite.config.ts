/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv, type Plugin } from "vite";

const backend = process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:8000";

/** 假資料模式不可以碰任何真後端（預設埠上可能正開著別人的資料）：不設代理，假資料沒接住的請求直接失敗。 */
const unmocked: Plugin = {
  name: "unmocked-api",
  configureServer(server) {
    server.middlewares.use("/api", (req, res) => {
      const path = `${req.method} ${req.originalUrl ?? req.url}`;
      server.config.logger.error(`假資料沒有接住：${path}`);
      res.statusCode = 501;
      res.setHeader("content-type", "application/json; charset=utf-8");
      res.end(JSON.stringify({ code: "not_mocked", detail: `假資料沒有接住：${path}` }));
    });
  },
};

export default defineConfig(({ mode }) => {
  const mocked = loadEnv(mode, process.cwd(), "VITE_").VITE_API_MOCK === "1";
  return {
    plugins: [react(), ...(mocked ? [unmocked] : [])],
    // /api 由 dev server 轉給後端，後端不必開 CORS。只綁本機（沒有登入）。
    // 原型不走代理：和前端同源的話，原型裡的程式能讀寫所有專案。iframe 一律用後端給的完整 preview_url。
    // 上傳的網站與原型在別的來源，不可以把主畫面嵌進去騙點擊
    server: { host: "127.0.0.1", port: 5173, strictPort: true, proxy: (mocked ? {} : { "/api": backend }) as Record<string, string>, headers: { "Content-Security-Policy": "frame-ancestors 'self'" } },
    test: {
      environment: "jsdom",
      testTimeout: 15_000,
      environmentOptions: { jsdom: { url: "http://localhost/" } },
      setupFiles: ["./src/test/setup.ts"],
      include: ["src/**/*.test.{ts,tsx}"],
      css: { modules: { classNameStrategy: "non-scoped" } },
    },
  };
});
