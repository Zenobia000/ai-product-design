/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const backend = process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // 同源：/api 與原型固定網址 /live 由 dev server 轉給後端，後端不必開 CORS。只綁本機（沒有登入）。
  server: { host: "127.0.0.1", port: 5173, strictPort: true, proxy: { "/api": backend, "/live": backend } },
  test: {
    environment: "jsdom",
    testTimeout: 15_000,
    environmentOptions: { jsdom: { url: "http://localhost/" } },
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    css: { modules: { classNameStrategy: "non-scoped" } },
  },
});
