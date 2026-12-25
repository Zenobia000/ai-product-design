// 以真正的程序檢查：只綁定 127.0.0.1、埠被占用時的說明，以及付費測試的開關。
import { AUTH } from "../../fixtures/tokens.ts";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { request } from "node:http";
import { connect, createServer, type AddressInfo } from "node:net";
import { mkdtempSync, rmSync } from "node:fs";
import { networkInterfaces, tmpdir } from "node:os";
import { join } from "node:path";
import { afterAll, describe, test } from "vitest";

const ROOT = new URL("../../../", import.meta.url);
// 同一個資料夾只能有一個程序，所以每個程序用自己的資料夾。
const temp = mkdtempSync(join(tmpdir(), "uxt-process-"));
let folders = 0;
afterAll(() => rmSync(temp, { recursive: true, force: true }));
function node(args: string[], env: Record<string, string>, dir = join(temp, String(++folders))) {
  const child = spawn(process.execPath, args, { cwd: ROOT, env: { ...process.env, ANTHROPIC_API_KEY: "", UXT_ALLOW_PAID: "", UXT_DATA_DIR: join(dir, "data"), UXT_SECRETS_DIR: join(dir, "secrets"), ...env } });
  let output = "";
  for (const stream of [child.stdout, child.stderr]) stream.setEncoding("utf8").on("data", (chunk) => { output += chunk; });
  return { child, closed: once(child, "close"), output: () => output };
}
async function listen() {
  const server = createServer().listen(0, "127.0.0.1");
  await once(server, "listening");
  return { server, port: (server.address() as AddressInfo).port };
}
const canConnect = (host: string, port: number) => new Promise<boolean>((resolve) => {
  const socket = connect({ host, port, timeout: 1000 });
  const done = (ok: boolean) => { socket.destroy(); resolve(ok); };
  socket.on("connect", () => done(true)).on("error", () => done(false)).on("timeout", () => done(false));
});

// 各測試使用自己的埠與程序，互不影響，所以同時執行。
describe.concurrent("真正的程序", () => {
  test("後端只接受 127.0.0.1 的連線", async ({ expect }) => {
    const { server, port } = await listen();
    server.close();
    await once(server, "close");
    const backend = node(["src/server/main.ts"], { UXT_PORT: String(port) });
    try {
      await expect.poll(backend.output, { timeout: 40_000 }).toContain(`http://127.0.0.1:${port}`);
      expect(await canConnect("127.0.0.1", port)).toBe(true);
      const others = Object.values(networkInterfaces()).flatMap((list) => list ?? []).filter((a) => !a.internal && !a.address.startsWith("fe80")).map((a) => a.address);
      const reachable = await Promise.all(["::1", ...others].map(async (address) => ((await canConnect(address, port)) ? address : null)));
      expect(reachable.filter(Boolean)).toEqual([]);
    } finally {
      backend.child.kill();
      await backend.closed;
    }
  }, 60_000); // 電腦忙碌時單獨啟動一次就要 4～9 秒，這裡又同時啟動好幾個

  test("埠被占用時說明原因並結束", async ({ expect }) => {
    const { server, port } = await listen();
    try {
      const backend = node(["src/server/main.ts"], { UXT_PORT: String(port) });
      expect((await backend.closed)[0]).toBe(1);
      expect(backend.output()).toContain("已被其他程式使用");
    } finally { server.close(); }
  }, 20_000);

  test.for([
    ["都沒有", {}], ["只有金鑰", { ANTHROPIC_API_KEY: "fake-key-for-tests" }], ["只有允許付費", { UXT_ALLOW_PAID: "1" }], ["允許付費不是 1", { ANTHROPIC_API_KEY: "fake-key-for-tests", UXT_ALLOW_PAID: "true" }],
  ] as [string, Record<string, string>][])("test:live 不執行：%s", { timeout: 20_000 }, async ([, env], { expect }) => {
    const live = node(["node_modules/vitest/vitest.mjs", "run", "--mode", "live"], env);
    expect((await live.closed)[0]).toBe(1);
    expect(live.output()).toContain("沒有執行");
  });
});

// 依序執行，不和上面同時啟動太多程序。
describe("真正的程序：開放給其他容器與資料夾鎖", () => {
  test("設定 UXT_HOST 後，從自己的網路位址也連得到；Host 不在清單就拒絕", async ({ expect, skip }) => {
    const address = Object.values(networkInterfaces()).flatMap((list) => list ?? []).find((a) => !a.internal && a.family === "IPv4")?.address;
    if (!address) return skip("這台電腦沒有對外的網路位址");
    const { server, port } = await listen();
    server.close();
    await once(server, "close");
    const backend = node(["src/server/main.ts"], { UXT_PORT: String(port), UXT_HOST: address, UXT_ALLOWED_HOSTS: "tester" });
    const get = (host: string) => new Promise<number>((resolve, reject) => { request({ host: address, port, path: "/api/v1/projects", headers: { ...AUTH, host } }, (r) => { r.resume(); resolve(r.statusCode!); }).on("error", reject).end(); });
    try {
      await expect.poll(backend.output, { timeout: 20_000 }).toContain("已啟動");
      expect(await get(`tester:${port}`)).toBe(200);
      expect(await get(`${address}:${port}`)).toBe(403);
    } finally {
      backend.child.kill();
      await backend.closed;
    }
  }, 60_000);

  test("同一個資料夾：第二個程序說明原因並結束；前一個被強制結束後可以再啟動", async ({ expect }) => {
    const dir = join(temp, "shared"), start = async () => {
      const { server, port } = await listen();
      server.close();
      await once(server, "close");
      return node(["src/server/main.ts"], { UXT_PORT: String(port) }, dir);
    };
    const first = await start();
    try {
      await expect.poll(first.output, { timeout: 20_000 }).toContain("已啟動");
      const second = await start();
      expect((await second.closed)[0]).toBe(1);
      expect(second.output()).toContain("已經在另一個視窗執行");
    } finally { first.child.kill("SIGKILL"); await first.closed; }
    const again = await start();
    try { await expect.poll(again.output, { timeout: 20_000 }).toContain("已啟動"); } finally { again.child.kill(); await again.closed; }
  }, 60_000);
});
