// @vitest-environment node
import { afterEach, describe, expect, it, vi } from "vitest";
import config from "../../vite.config";

const load = () => (config as (env: { mode: string; command: "serve" }) => { server: { proxy: object }; plugins: unknown[] })({ mode: "development", command: "serve" });

describe("開發伺服器的代理", () => {
  afterEach(() => vi.unstubAllEnvs());

  it("假資料模式不轉給任何後端", () => {
    vi.stubEnv("VITE_API_MOCK", "1");
    expect(load().server.proxy).toEqual({});
    expect(JSON.stringify(load().plugins)).toContain("unmocked-api");
  });

  it("接真後端時照舊轉給 INSIGHTDOCK_API 或本機 8000", () => {
    vi.stubEnv("VITE_API_MOCK", "");
    expect(load().server.proxy).toEqual({ "/api": process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:8000" });
    expect(JSON.stringify(load().plugins)).not.toContain("unmocked-api");
  });
});
