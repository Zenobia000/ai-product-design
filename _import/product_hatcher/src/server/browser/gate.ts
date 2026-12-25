// 測試瀏覽器唯一的對外出口：本機 SOCKS5 轉接。預設全部拒絕，只放行受測版本；公開網路另由 session.ts 逐一核准（tester-isolation-design.md B）。
// 在「解析完網域、真正連線」時檢查，所以轉址、WebSocket、背景請求，以及解析到內部位址的網域都會被擋下。
import { lookup } from "node:dns/promises";
import { once } from "node:events";
import { BlockList, connect, createServer, isIP, isIPv4, type AddressInfo, type LookupFunction, type Socket } from "node:net";
import { networkInterfaces } from "node:os";

/** 操作介面、離線報告與修改版預覽（ADR-0002）。 */
export const PRODUCT_PORTS = [4310, 4311, 4312];

/** 統一寫法：小寫、去掉結尾的點與方括號；IPv6 縮成標準寫法，內含 IPv4 的換成 IPv4。 */
export function plainHost(host: string): string {
  const name = host.toLowerCase().replace(/^\[|\]$/g, "").replace(/%.*$/, "").replace(/\.+$/, "");
  if (isIP(name) !== 6) return name;
  const ip = new URL(`http://[${name}]`).hostname.slice(1, -1), mapped = /^::ffff:([0-9a-f]{1,4}):([0-9a-f]{1,4})$/.exec(ip);
  return mapped ? mapped.slice(1).flatMap((x) => { const n = parseInt(x, 16); return [n >> 8, n & 255]; }).join(".") : ip;
}

const reserved = new BlockList(), global6 = new BlockList(), reserved6 = new BlockList();
for (const [net, bits] of [["0.0.0.0", 8], ["10.0.0.0", 8], ["100.64.0.0", 10], ["127.0.0.0", 8], ["169.254.0.0", 16], ["172.16.0.0", 12], ["192.0.0.0", 24], ["192.0.2.0", 24], ["192.88.99.0", 24], ["192.168.0.0", 16], ["198.18.0.0", 15], ["198.51.100.0", 24], ["203.0.113.0", 24], ["224.0.0.0", 3]] as const) reserved.addSubnet(net, bits, "ipv4");
// IPv6 只有 2000::/3 是公開位址；其中的 Teredo、文件用與 6to4 會夾帶別的位址，也不算。
global6.addSubnet("2000::", 3, "ipv6");
for (const [net, bits] of [["2001::", 23], ["2001:db8::", 32], ["2002::", 16], ["3fff::", 20]] as const) reserved6.addSubnet(net, bits, "ipv6");
/** 公開網際網路的位址。內部網路、本機、雲端 metadata（169.254.169.254）等都不是。 */
export function isPublicAddress(address: string): boolean {
  const ip = plainHost(address);
  return isIPv4(ip) ? !reserved.check(ip, "ipv4") : isIP(ip) === 6 && global6.check(ip, "ipv6") && !reserved6.check(ip, "ipv6");
}
export function isLocalAddress(address: string): boolean {
  const ip = plainHost(address);
  return /^(127|0)\./.test(ip) || ip === "::1" || ip === "::";
}
/** 雲端 metadata 與同網段自動位址；即使被列為受測版本也不連。 */
const isLinkLocal = (address: string) => /^(169\.254\.|fe[89ab][0-9a-f]:|fd00:ec2:)/.test(plainHost(address));
/** 本機位址，或這台電腦（容器）自己的任何一個網路位址；UXT_HOST 開放後，本產品的埠從那裡也連得到。 */
function isOwnAddress(address: string): boolean {
  const ip = plainHost(address);
  return isLocalAddress(ip) || Object.values(networkInterfaces()).some((list) => list?.some((a) => plainHost(a.address) === ip));
}

/** 比對清單用的「主機:埠」。 */
export function hostPort(url: string): string {
  const { hostname, port, protocol } = new URL(url);
  return `${plainHost(hostname)}:${port || (/^(https|wss):$/.test(protocol) ? 443 : 80)}`;
}

export type GateOptions = {
  /** 4310～4312 以外也屬於本產品的埠；即使列在受測版本裡也不能連。 */
  blockedPorts?: readonly number[];
  /** 唯一能放行的預覽埠（ADR-0002、ADR-0004）；4310 永遠封鎖。 */
  previewPort?: number | null;
  /** 受測版本的 <名稱>.localhost 實際在哪一台主機，例如 preview:4174；只由部署設定。 */
  upstream?: { host: string; port: number } | null;
};
const RESOURCE_TYPES = ["document", "stylesheet", "image", "media", "font", "script", "texttrack", "xhr", "fetch", "eventsource", "websocket", "manifest", "other"] as const;
type ResourceType = (typeof RESOURCE_TYPES)[number];
/** 契約 task-attempt 的 blockedConnections。不記路徑與查詢字串。 */
export type Refusal = { host: string; port: number; reason: "not_allowed" | "internal_address" | "port_not_allowed"; count: number; resourceType: ResourceType | null; actionIds: [string, ...string[]] | null };
const typeOf = (type: string): ResourceType => RESOURCE_TYPES.find((t) => t === type) ?? "other";
export type Gate = {
  server: string;
  /** 換一批受測版本的來源；之前的全部失效。 */
  allow(origins: readonly string[]): void;
  isTarget(url: string): boolean;
  /** 核准一次對公開網路的連線；沒有核准過的一律拒絕。 */
  admit(url: string, resourceType: string): void;
  /** 記下在別處擋掉的請求。 */
  refuse(url: string, resourceType: string): void;
  /** 接下來擋下的連線算在哪個操作期間；null 代表不在操作期間。 */
  during(actionId: string | null): void;
  /** 上次 allow() 之後擋下的連線，不重複。 */
  refused(): Refusal[];
  /** 有位置因上限沒有列在 refused()。 */
  refusedTruncated(): boolean;
  close(): void;
};

/** blockedPorts 只能增加封鎖的埠。 */
export function blockedPorts(extraPorts: readonly number[] = [], previewPort: number | null = null): Set<number> {
  const blocked = new Set([...PRODUCT_PORTS, ...extraPorts]);
  if (previewPort === 4311 || previewPort === 4312) blocked.delete(previewPort);
  return blocked;
}

type Route = { addresses: string[]; host?: string; port: number };
/** 給 connect 用的解析：只回傳已經檢查過的位址。 */
const only = (addresses: string[]): LookupFunction => (_name, { all }, done) => {
  const list = addresses.map((address) => ({ address, family: isIP(address) }));
  if (all) done(null, list); else done(null, list[0]!.address, list[0]!.family);
};

const GRANTED = Buffer.from([5, 0, 0, 1, 0, 0, 0, 0, 0, 0]);
const REFUSED = Buffer.from([5, 5, 0, 1, 0, 0, 0, 0, 0, 0]); // 連線被拒絕
/** 核准後多久內可以連線。瀏覽器忙碌或重試時會晚一點才真的連。 */
const WEB_PORTS = new Set([80, 443]);
/**
 * Chromium 自己的連線，和受測網頁無關；一樣不能連，但不列入紀錄：表單自動填入，以及在輸入框打字時下載拼字字典。
 * 主機與埠要完全相同。網頁自己連這些主機時，fetch、圖片、表單等會先經過 refuse()，照樣記錄；
 * worker 與 service worker 的 WebSocket、WebRTC 走 TCP 或 TLS 的 TURN 不會經過，和瀏覽器自己的連線分不開，所以不會記錄（isolation.test.ts 有實測）。
 */
const BROWSER_OWN = new Set(["content-autofill.googleapis.com:443", "redirector.gvt1.com:443"]);
const TICKET_MS = 30_000, MAX_REFUSED = 20, MAX_PER_HOST = 3, MAX_TYPES = 3, MAX_ACTIONS = 50;

export async function startGate(options: GateOptions = {}): Promise<Gate> {
  const own = blockedPorts(options.blockedPorts, options.previewPort ?? null), clients = new Set<Socket>();
  /** 每個主機第一次解析到哪一類位址；換任務也不清除，否則網域可以趁換任務時改指到內部。 */
  const kinds = new Map<string, "public" | "internal">();
  let targets = new Set<string>(), refused = new Map<string, Refusal>(), tickets = new Map<string, { until: number; type: ResourceType | null }>(), acting: string | null = null;
  /** 已經列出的主機、埠與原因，以及各自分開列的類型。每個位置最多 5 筆：image、other 與最先出現的 3 種；一個位置用再多類型也擠不掉別的位置。 */
  let places = new Map<string, { host: string; types: Set<ResourceType | null> }>(), truncated = false;
  /** 同一主機最多 3 個位置，否則網頁對一個主機試很多埠，就能把別的主機擠掉。 */
  const room = (host: string) => places.size < MAX_REFUSED && [...places.values()].filter((x) => x.host === host).length < MAX_PER_HOST;
  const ticket = (key: string) => { const found = tickets.get(key); return found && found.until > Date.now() ? found : null; };

  /** 只看字面判斷原因，不為了被擋下的網域去查 DNS，查詢本身也會把網域名稱送出去。 */
  const note = (key: string, seenType: ResourceType | null, resolvedInside = false) => {
    const at = key.lastIndexOf(":"), host = key.slice(0, at), port = Number(key.slice(at + 1));
    const inside = resolvedInside || (isIP(host) ? !isPublicAddress(host) : !host.includes(".") || host.endsWith(".localhost") || host.endsWith(".internal"));
    const reason = inside ? "internal_address" : WEB_PORTS.has(port) ? "not_allowed" : "port_not_allowed", place = `${key} ${reason}`, types = places.get(place)?.types ?? new Set();
    const resourceType = seenType === "image" || types.has(seenType) || types.size < MAX_TYPES ? seenType : "other", id = `${place} ${resourceType}`, known = refused.get(id);
    if (known) {
      known.count++;
      if (acting && !known.actionIds?.includes(acting) && (known.actionIds?.length ?? 0) < MAX_ACTIONS) known.actionIds = known.actionIds ? [...known.actionIds, acting] : [acting];
    }
    else if (!host || host.length > 253 || /[\s/?#@]/.test(host) || !(port > 0)) return;
    else if (!places.has(place) && !room(host)) truncated = true;
    else {
      if (resourceType !== "image" && resourceType !== "other") types.add(resourceType);
      places.set(place, { host, types });
      refused.set(id, { host, port, reason, count: 1, resourceType, actionIds: acting ? [acting] : null });
    }
  };
  /** 決定要連到哪裡；null 代表拒絕。addresses 都檢查過，連線時只用這幾個，不會再解析一次。 */
  async function route(host: string, port: number): Promise<Route | "inside" | null> {
    const name = plainHost(host), key = `${name}:${port}`, listed = targets.has(key);
    if (!listed && !(WEB_PORTS.has(port) && ticket(key))) return null;
    if (listed && options.upstream && name.endsWith(".localhost")) return { addresses: [], ...options.upstream };
    const found = isIP(name) ? [name] : name === "localhost" || name.endsWith(".localhost") ? ["127.0.0.1"] : (await lookup(name, { all: true })).map((a) => a.address);
    if (!found.length || found.some(isLinkLocal) || (own.has(port) && found.some(isOwnAddress))) return "inside";
    const kind = found.every(isPublicAddress) ? "public" : "internal";
    // 同時回公開與內部位址，一定不是正常的受測版本：只當成「內部」會讓它躲過下面的改指向檢查。
    if (kind !== "public" && (!listed || found.some(isPublicAddress))) return "inside";
    // 網域一開始是公開位址，後來卻指向內部，就是想繞進來。
    if ((kinds.get(name) ?? kind) !== kind) return "inside";
    kinds.set(name, kind);
    return { addresses: found, port };
  }

  async function serve(client: Socket): Promise<void> {
    let buffer = Buffer.alloc(0);
    const need = async (n: number) => {
      while (buffer.length < n) {
        const chunk: Buffer | null = client.read();
        if (chunk) buffer = Buffer.concat([buffer, chunk]);
        else if (client.readableEnded || client.destroyed) throw new Error("closed");
        else await Promise.race([once(client, "readable"), once(client, "close")]);
      }
    };
    const take = async (n: number) => { await need(n); const part = buffer.subarray(0, n); buffer = buffer.subarray(n); return part; };

    const methods = (await take(2))[1]!;
    await take(methods);
    client.write(Buffer.from([5, 0]));
    const [, command, , kind] = await take(4);
    const host = kind === 1 ? (await take(4)).join(".")
      : kind === 3 ? (await take((await take(1))[0]!)).toString("latin1")
      : (await take(16)).toString("hex").replace(/(.{4})(?!$)/g, "$1:");
    const port = (await take(2)).readUInt16BE();
    let found = true;
    const to = command === 1 ? await route(host, port).catch(() => { found = false; return null; }) : null; // 網域不存在不是我們擋的
    if (!to || to === "inside") {
      if (found && !BROWSER_OWN.has(`${plainHost(host)}:${port}`)) note(`${plainHost(host)}:${port}`, ticket(`${plainHost(host)}:${port}`)?.type ?? null, to === "inside");
      return void client.end(REFUSED);
    }
    if (client.destroyed) return;
    // 有好幾個位址時依序嘗試：第一個常是 IPv6，而容器多半沒有 IPv6 網路。
    const upstream = connect("host" in to ? { host: to.host!, port: to.port } : { host: plainHost(host), port: to.port, autoSelectFamily: true, lookup: only(to.addresses) });
    client.on("close", () => upstream.destroy());
    try { await once(upstream, "connect"); } catch { return void client.end(REFUSED); }
    upstream.on("error", () => client.destroy()).on("close", () => client.destroy());
    client.write(GRANTED);
    if (buffer.length) upstream.write(buffer);
    client.pipe(upstream);
    upstream.pipe(client);
  }

  const server = createServer((client) => {
    clients.add(client);
    client.on("error", () => client.destroy()).on("close", () => clients.delete(client));
    serve(client).catch(() => client.destroy());
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  return {
    server: `socks5://127.0.0.1:${(server.address() as AddressInfo).port}`,
    allow(origins) { targets = new Set(origins.map(hostPort)); refused = new Map(); places = new Map(); truncated = false; tickets = new Map(); acting = null; },
    isTarget: (url) => targets.has(hostPort(url)),
    admit(url, resourceType) {
      const key = hostPort(url), type = typeOf(resourceType), old = ticket(key);
      tickets.set(key, { until: Date.now() + TICKET_MS, type: old && old.type !== type ? null : type }); // 同一主機有好幾種時分不出是哪一種，就不猜
    },
    refuse: (url, resourceType) => note(hostPort(url), typeOf(resourceType)),
    during(actionId) { acting = actionId; },
    refused: () => [...refused.values()].map((x) => ({ ...x, actionIds: x.actionIds && [...x.actionIds] as [string, ...string[]] })),
    refusedTruncated: () => truncated,
    close() { server.close(); for (const client of clients) client.destroy(); },
  };
}
