import { expect, test } from "vitest";
import { loadConfig } from "../../src/server/config.ts";
import { blockedTargets } from "../../src/server/internal/index.ts";
import { TOKENS } from "../fixtures/tokens.ts";

const blocks = (env: Record<string, string> = {}) => blockedTargets(loadConfig({ ...TOKENS, ...env }));
const LOCAL = ["127.0.0.1", "localhost", "x.localhost", "a.b.localhost", "LOCALHOST", "127.1", "0x7f000001", "127.0.0.2", "0.0.0.0", "[::1]", "[::]"];

test.each(LOCAL)("%s：backend 的兩個埠與本服務的埠都不能受測", (host) => {
  const blocked = blocks();
  for (const port of [8000, 8001, 4310]) expect(blocked(`http://${host}:${port}/`), `${host}:${port}`).toBe(true);
});
test.each(["127.0.0.1:9000", "localhost:9000", "x.localhost:9000", "0.0.0.0:9000", "localhost"])("封鎖清單寫 %s，其他本機寫法一樣擋", (entry) => {
  const blocked = blocks({ UXT_BLOCKED_HOSTS: entry });
  for (const host of LOCAL) expect(blocked(`http://${host}:9000/`), host).toBe(true);
});
test("預覽主機照常可以受測，其他主機不行", () => {
  const blocked = blocks({ UXT_BLOCKED_HOSTS: "api:8000,frontend", UXT_TARGET_HOSTS: "preview:4174" });
  for (const url of ["http://127.0.0.1:4173/", "http://localhost:4173/", "http://prj_x-v1.localhost:4174/", "http://preview:4174/"]) expect(blocked(url), url).toBe(false);
  for (const url of ["http://api:8000/", "http://frontend:5173/", "http://preview:4175/", "https://example.com/", "http://notlocalhost:4173/", "http://localhost.example.com/"]) expect(blocked(url), url).toBe(true);
});
