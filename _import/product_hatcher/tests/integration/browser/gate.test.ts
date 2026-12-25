// 對外出口：直接以 SOCKS5 連線檢查，不需要啟動瀏覽器。
import { once } from "node:events";
import { connect } from "node:net";
import { networkInterfaces } from "node:os";
import { afterAll, beforeAll, expect, onTestFinished, test, vi } from "vitest";
import { resolveTo, route } from "../../fixtures/public-net.ts";
import { isPublicAddress, startGate, type Gate, type GateOptions } from "../../../src/server/browser/gate.ts";
import { serve } from "./support.ts";

vi.mock("node:dns/promises", async (real) => (await import("../../fixtures/public-net.ts")).fakeDns(await real()));
vi.mock("node:net", async (real) => (await import("../../fixtures/public-net.ts")).fakeNet(await real()));

let site: Awaited<ReturnType<typeof serve>>;
beforeAll(async () => { site = await serve((_, res) => res.end("hello")); });
afterAll(async () => { await site.close(); });
async function gate(origins: string[], options: GateOptions = {}): Promise<Gate> {
  const made = await startGate(options);
  onTestFinished(() => made.close());
  made.allow(origins);
  return made;
}

const name = (host: string) => Buffer.concat([Buffer.from([3, host.length]), Buffer.from(host)]);
const v4 = (...bytes: number[]) => Buffer.from([1, ...bytes]);
const v6 = (hex: string) => Buffer.concat([Buffer.from([4]), Buffer.from(hex.padStart(32, "0"), "hex")]);
async function request(gate: Gate, address: Buffer, port: number): Promise<string> {
  const socket = connect(Number(new URL(gate.server).port), "127.0.0.1"), chunks: Buffer[] = [];
  const portBytes = Buffer.alloc(2);
  portBytes.writeUInt16BE(port);
  socket.on("data", (c) => chunks.push(Buffer.from(c))).on("error", () => {});
  socket.write(Buffer.concat([Buffer.from([5, 1, 0, 5, 1, 0]), address, portBytes, Buffer.from("GET / HTTP/1.0\r\n\r\n")]));
  await once(socket, "close");
  const reply = Buffer.concat(chunks);
  return reply[3] === 0 ? reply.subarray(12).toString() : "refused";
}

const LOCAL: [string, Buffer][] = [
  ["127.0.0.1", v4(127, 0, 0, 1)], ["127.1.2.3", v4(127, 1, 2, 3)], ["0.0.0.0", v4(0, 0, 0, 0)], ["::1", v6("1")], ["::ffff:127.0.0.1", v6("ffff7f000001")],
  ["localhost", name("localhost")], ["LOCALHOST.", name("LOCALHOST.")], ["app.localhost", name("app.localhost")],
];

test("只有列出的主機與埠可以連；寫法不同但同一個位址也算", async () => {
  const open = await gate([site.origin, `http://localhost:${site.port}`]);
  for (const [text, address] of LOCAL.filter(([x]) => ["127.0.0.1", "::ffff:127.0.0.1", "localhost", "LOCALHOST."].includes(x))) expect(await request(open, address, site.port), text).toContain("hello");
  expect(open.refused()).toEqual([]);
  open.allow([]); // 換一批之後，舊的就不能連
  expect(await request(open, v4(127, 0, 0, 1), site.port)).toBe("refused");
});

test("預設全部拒絕：本機、內部與 metadata 位址，各種寫法都一樣，並記下原因與次數", async () => {
  const closed = await gate(["http://target.example"]);
  for (const [text, address] of LOCAL) expect(await request(closed, address, site.port), text).toBe("refused");
  for (const address of [v4(169, 254, 169, 254), v4(10, 0, 0, 5), v6("fd000ec2000000000000000000000254"), v6("0064ff9b0000000000000000a9fea9fe"), name("backend"), name("metadata.google.internal")]) expect(await request(closed, address, 80)).toBe("refused");
  expect(closed.refused()).toEqual(expect.arrayContaining([
    { host: "127.0.0.1", port: site.port, reason: "internal_address", count: 2, resourceType: null, actionIds: null }, { host: "localhost", port: site.port, reason: "internal_address", count: 2, resourceType: null, actionIds: null },
    { host: "169.254.169.254", port: 80, reason: "internal_address", count: 1, resourceType: null, actionIds: null }, { host: "backend", port: 80, reason: "internal_address", count: 1, resourceType: null, actionIds: null },
  ]));
  await request(closed, name("cdn.example"), 443);
  await request(closed, name("cdn.example"), 8443);
  expect(closed.refused().filter((x) => x.host === "cdn.example")).toEqual([{ host: "cdn.example", port: 443, reason: "not_allowed", count: 1, resourceType: null, actionIds: null }, { host: "cdn.example", port: 8443, reason: "port_not_allowed", count: 1, resourceType: null, actionIds: null }]);
  for (let i = 0; i < 30; i++) await request(closed, name(`x${i}.example`), 443);
  expect(closed.refused()).toHaveLength(20);
});

test("本產品自己的埠、metadata：就算列為受測版本也不能連；從自己的網路位址繞也不行", async () => {
  const own = Object.values(networkInterfaces()).flatMap((list) => list ?? []).find((a) => !a.internal && a.family === "IPv4")?.address, wide = await serve((_, res) => res.end("hello"), "0.0.0.0");
  try {
    const hosts = ["127.0.0.1", "localhost", ...(own ? [own] : [])], origins = hosts.map((h) => `http://${h}:${wide.port}`);
    const open = await gate(origins), blocked = await gate(origins, { blockedPorts: [wide.port] });
    for (const host of hosts) for (const address of [name(host), ...(host === "localhost" ? [] : [v4(...host.split(".").map(Number)), v6(`ffff${Buffer.from(host.split(".").map(Number)).toString("hex")}`)])]) {
      expect(await request(open, address, wide.port), host).toContain("hello");
      expect(await request(blocked, address, wide.port), host).toBe("refused");
    }
  } finally { await wide.close(); }
  const product = await gate(["http://127.0.0.1:4310", "http://127.0.0.1:4311", "http://127.0.0.1:4312", "http://169.254.169.254"]);
  for (const port of [4310, 4311, 4312]) expect(await request(product, v4(127, 0, 0, 1), port)).toBe("refused");
  expect(await request(product, v4(169, 254, 169, 254), 80)).toBe("refused");
  expect(product.refused().map((x) => x.reason)).toEqual(Array(4).fill("internal_address"));
});

test("核准過的公開網址解析到內部位址時仍拒絕；核准不影響其他埠", async () => {
  const open = await gate([]);
  open.admit("http://localhost/x.png", "image");
  open.admit("http://10.0.0.5/x.png", "image");
  open.admit(`http://127.0.0.1:${site.port}/x.png`, "image");
  for (const [address, port] of [[name("localhost"), 80], [v4(10, 0, 0, 5), 80], [v4(127, 0, 0, 1), site.port]] as const) expect(await request(open, address, port)).toBe("refused");
});

test("受測版本的 <名稱>.localhost 轉到部署設定的主機；沒列出的名稱不轉", async () => {
  const open = await gate(["http://shop-v2.localhost:4174"], { upstream: { host: "127.0.0.1", port: site.port } });
  expect(await request(open, name("shop-v2.localhost"), 4174)).toContain("hello");
  for (const [host, port] of [["shop-v1.localhost", 4174], ["shop-v2.localhost", 80], ["localhost", 4174]] as const) expect(await request(open, name(host), port), host).toBe("refused");
});

test("公開位址的判斷", () => {
  for (const ip of ["8.8.8.8", "1.1.1.1", "2606:4700:4700::1111", "::ffff:8.8.8.8"]) expect(isPublicAddress(ip), ip).toBe(true);
  for (const ip of ["10.1.1.1", "172.16.0.1", "172.31.255.255", "192.168.1.1", "100.64.0.1", "127.0.0.1", "0.0.0.0", "169.254.169.254", "224.0.0.1", "255.255.255.255", "198.18.0.1", "::", "::1", "fe80::1", "fe80::1%eth0", "fc00::1", "fd00:ec2::254", "ff02::1",
    "::ffff:10.0.0.1", "::ffff:a00:1", "0:0:0:0:0:ffff:0a00:0001", "64:ff9b::a00:1", "2002:a00:1::", "2001:0:1::", "2001:db8::1", "不是位址", ""]) expect(isPublicAddress(ip), ip).toBe(false);
});

test("網域有好幾個位址：第一個連不上就試下一個；有任何一個是內部位址就整個拒絕", async () => {
  // 測試伺服器只聽 127.0.0.1，所以 ::1 一定連不上。
  resolveTo("many.test", ["::1", "127.0.0.1"]);
  resolveTo("mixed.test", ["8.8.8.8", "10.0.0.5"]);
  const open = await gate([`http://many.test:${site.port}`]);
  expect(await request(open, name("many.test"), site.port)).toContain("hello");
  open.admit("http://mixed.test/x.png", "image");
  expect(await request(open, name("mixed.test"), 80)).toBe("refused");
  expect(open.refused()).toEqual([{ host: "mixed.test", port: 80, reason: "internal_address", count: 1, resourceType: "image", actionIds: null }]);
});

test("受測網站的網域改指到另一類位址時拒絕（DNS 改指向）", async () => {
  resolveTo("rebind.test", "127.0.0.1");
  const open = await gate([`http://rebind.test:${site.port}`]);
  expect(await request(open, name("rebind.test"), site.port)).toContain("hello");
  resolveTo("rebind.test", "8.8.8.8");
  expect(await request(open, name("rebind.test"), site.port)).toBe("refused");
});

test("換任務不會忘記網域原本是公開位址；當成圖片主機連過的也算", async () => {
  resolveTo("later.test", "93.184.216.200"); // 假的公開位址，轉到測試伺服器
  resolveTo("asset.test", "93.184.216.201");
  route("93.184.216.200", 80, site.port);
  route("93.184.216.201", 80, site.port);
  const open = await gate(["http://later.test"]);
  open.admit("http://asset.test/a.png", "image");
  for (const host of ["later.test", "asset.test"]) expect(await request(open, name(host), 80), host).toContain("hello");
  resolveTo("later.test", "10.0.0.5");
  resolveTo("asset.test", "10.0.0.5");
  open.allow(["http://later.test", "http://asset.test"]);
  for (const host of ["later.test", "asset.test"]) expect(await request(open, name(host), 80), host).toBe("refused");
  expect(open.refused()).toEqual(["later.test", "asset.test"].map((host) => ({ host, port: 80, reason: "internal_address", count: 1, resourceType: null, actionIds: null })));
});

test("受測網域同時回公開與內部位址：一律拒絕，順序不影響；只回內部位址的預覽主機可以連", async () => {
  for (const [host, addresses] of [["mixed-a.example", ["93.184.216.200", "10.9.8.7"]], ["mixed-b.example", ["10.9.8.7", "93.184.216.200"]]] as const) {
    resolveTo(host, [...addresses]);
    for (const address of addresses) route(address, 80, site.port);
    const open = await gate([`http://${host}`]);
    expect(await request(open, name(host), 80), host).toBe("refused");
    expect(open.refused()).toEqual([{ host, port: 80, reason: "internal_address", count: 1, resourceType: null, actionIds: null }]);
  }
  resolveTo("preview-only", "10.9.8.7");
  expect(await request(await gate(["http://preview-only"]), name("preview-only"), 80)).toContain("hello");
});

test("資源類型與操作：同一主機依類型分開列，操作不重複、有上限，換任務就清掉", async () => {
  const g = await gate(["http://target.example"]), url = "http://cdn.example/a", list = () => g.refused().map(({ resourceType, count, actionIds }) => [resourceType, count, actionIds]);
  g.refuse(url, "image");
  g.during("act_1");
  for (const type of ["image", "image", "script", "ping"]) g.refuse(url, type);
  g.during("act_2");
  g.refuse(url, "image");
  g.during(null);
  g.refuse(url, "image");
  expect(list()).toEqual([["image", 5, ["act_1", "act_2"]], ["script", 1, ["act_1"]], ["other", 1, ["act_1"]]]);
  for (let i = 3; i < 100; i++) { g.during(`act_${i}`); g.refuse(url, "image"); }
  expect(g.refused()[0]!.actionIds).toHaveLength(50);
  g.allow([]);
  g.refuse(url, "image");
  expect(list()).toEqual([["image", 1, null]]);
});

test("一個主機用再多類型也只佔 5 筆，擠不掉別的主機；次數不漏算，圖片一定分開列", async () => {
  const g = await gate(["http://target.example"]), types = ["script", "font", "fetch", "xhr", "media", "stylesheet", "document", "websocket", "ping", "image"];
  for (let i = 0; i < 30; i++) for (const type of [...types, ...types]) g.refuse(`http://x${i}.example/`, type);
  const rows = g.refused();
  expect([rows.length, new Set(rows.map((x) => x.host)).size]).toEqual([100, 20]);
  for (let i = 0; i < 20; i++) expect(rows.filter((x) => x.host === `x${i}.example`).map((x) => [x.resourceType, x.count])).toEqual([["script", 2], ["font", 2], ["fetch", 2], ["other", 12], ["image", 2]]);
});

test("一個主機試很多埠：只佔 3 個位置，擠不掉別的主機；清單標明不完整", async () => {
  const g = await gate(["http://target.example"]), list = () => g.refused().map((x) => `${x.host}:${x.port}`);
  for (const port of [9001, 9002, 9003]) g.refuse(`http://evil.example:${port}/`, "fetch");
  g.refuse("http://evil.example:9001/", "image");
  expect([list().length, g.refusedTruncated()]).toEqual([4, false]);
  for (let port = 9004; port <= 9100; port++) g.refuse(`http://evil.example:${port}/`, "fetch");
  g.refuse("http://10.0.0.5:8000/", "fetch");
  g.refuse("http://notevil.example/", "font");
  expect(list()).toEqual(["evil.example:9001", "evil.example:9002", "evil.example:9003", "evil.example:9001", "10.0.0.5:8000", "notevil.example:80"]);
  expect(g.refusedTruncated()).toBe(true);
  g.allow([]);
  expect([list(), g.refusedTruncated()]).toEqual([[], false]);
});

test("很多主機：最多 20 個，之後的只標明不完整；同一位置的類型太多不算不完整", async () => {
  const g = await gate(["http://target.example"]);
  for (let i = 0; i < 20; i++) for (const type of ["script", "font", "fetch", "xhr", "media"]) g.refuse(`http://x${i}.example/`, type);
  g.refuse("http://x0.example/", "image");
  expect([new Set(g.refused().map((x) => x.host)).size, g.refusedTruncated()]).toEqual([20, false]);
  expect(await request(g, name("backend"), 8000)).toBe("refused"); // 沒列出來，但一樣連不到
  expect([g.refused().some((x) => x.host === "backend"), g.refusedTruncated()]).toEqual([false, true]);
});

test("瀏覽器自己的連線一樣擋下但不記錄；主機或埠不同、或由網頁發出的照樣記錄", async () => {
  const g = await gate(["http://target.example"]), hosts = () => g.refused().map((x) => `${x.host}:${x.port} ${x.resourceType}`);
  for (const host of ["redirector.gvt1.com", "content-autofill.googleapis.com"]) expect(await request(g, name(host), 443)).toBe("refused");
  expect(hosts()).toEqual([]);
  for (const [host, port] of [["redirector.gvt1.com", 80], ["r1.gvt1.com", 443], ["redirector.gvt1.com.evil.example", 443]] as const) expect(await request(g, name(host), port)).toBe("refused");
  g.refuse("https://redirector.gvt1.com/x", "image");
  expect(hosts()).toEqual(["redirector.gvt1.com:80 null", "r1.gvt1.com:443 null", "redirector.gvt1.com.evil.example:443 null", "redirector.gvt1.com:443 image"]);
});

test("核准過、連線時才發現指向內部的圖片：仍記得是圖片；同一主機核准過不同類型就不猜", async () => {
  const g = await gate(["http://target.example"]);
  g.admit("http://10.0.0.5/a.png", "image");
  g.during("act_1");
  await request(g, v4(10, 0, 0, 5), 80);
  g.admit("http://10.0.0.5/a.js", "script");
  await request(g, v4(10, 0, 0, 5), 80);
  expect(g.refused().map((x) => [x.resourceType, x.actionIds])).toEqual([["image", ["act_1"]], [null, ["act_1"]]]);
});
