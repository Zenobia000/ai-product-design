// 假的公開網路：網域解析成公開位址，連線時轉到本機的測試伺服器，所以不必真的上網。
// 用法：測試檔用 vi.mock 把 node:dns/promises 與 node:net 換成 fakeDns、fakeNet；只影響產品程式，不影響 Playwright 與測試伺服器。
import type * as Dns from "node:dns/promises";
import type * as Net from "node:net";

const names = new Map<string, string | string[]>(), routes = new Map<string, number>();
/** 出口實際連過的「位址:埠」。 */
export const connected: string[] = [];

/** 讓網域解析到指定位址。 */
export const resolveTo = (name: string, address: string | string[]) => void names.set(name, address);
/** 讓連到這個位址與埠的連線轉到本機的測試伺服器。 */
export const route = (address: string, port: number, to: number) => void routes.set(`${address}:${port}`, to);
/** 讓 http://<name> 連到本機的測試伺服器；回傳它的來源。 */
export function publish(name: string, port: number): string {
  const known = names.get(name) ?? `93.184.216.${names.size + 1}`, address = [known].flat()[0]!;
  names.set(name, known);
  routes.set(`${address}:80`, port);
  return `http://${name}`;
}
export const fakeDns = (real: typeof Dns) => ({
  ...real,
  lookup: async (name: string, options: object) => (names.has(name) ? [names.get(name)!].flat().map((address) => ({ address, family: address.includes(":") ? 6 : 4 })) : real.lookup(name, options)),
});
export const fakeNet = (real: typeof Net) => ({
  ...real,
  connect: (to: { host: string; port: number; lookup?: Net.LookupFunction } | number, host?: string) => {
    if (typeof to === "number") return real.connect(to, host); // 測試自己連到轉接
    let addresses = [to.host];
    if (!real.isIP(to.host)) to.lookup?.(to.host, { all: true }, (_, list) => { addresses = (list as { address: string }[]).map((x) => x.address); });
    const keys = addresses.map((x) => `${x}:${to.port}`), port = keys.map((x) => routes.get(x)).find(Boolean);
    connected.push(...keys);
    return real.connect(port ? { host: "127.0.0.1", port } : to);
  },
});
