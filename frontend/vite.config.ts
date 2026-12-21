/// <reference types="vitest" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const backend = process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // 同源：/api 與 /demo 由 dev server 轉給後端，後端不必開 CORS（12 號文件 §3.3）
  server: { port: 5173, strictPort: true, proxy: { "/api": backend, "/demo": backend } },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    css: { modules: { classNameStrategy: "non-scoped" } },
  },
});
