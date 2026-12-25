import { expect, test } from "vitest";
import { hostPort, plainHost } from "../../../src/server/browser/gate.ts";
import { underPrefix } from "../../../src/server/browser/task.ts";

test("路徑前綴：以資料夾為界，不能用 ..、編碼或反斜線繞過", () => {
  const under = (path: string, prefix = "/shop/v1/") => underPrefix(`http://a.test${path}`, prefix);
  for (const path of ["/shop/v1/", "/shop/v1", "/shop/v1/a/b.html?x=/../#/..", "/shop/v1/%E8%AA%AA%E6%98%8E.html", "/shop/v1/a..b"]) expect(under(path), path).toBe(true);
  for (const path of ["/", "/shop", "/shop/v10/", "/shop/v1x", "/shop/v2/", "/shop/v1/../v2/", "/shop/v1/..%2fv2/", "/shop/v1/%2e%2e%2fv2", "/shop/v1/%252e%252e/v2", "/shop/v1/..%5cv2", "/shop/v1/%"]) expect(under(path), path).toBe(false);
  expect([under("/shop/v1/a", "/shop/v1"), under("/shop/v10", "/shop/v1"), under("/any%2f..%2fthing", "/")]).toEqual([true, false, true]);
});

test("主機的統一寫法", () => {
  for (const [text, plain] of [["LOCALHOST.", "localhost"], ["[::FFFF:127.0.0.1]", "127.0.0.1"], ["::ffff:7f00:1", "127.0.0.1"], ["0:0:0:0:0:0:0:1", "::1"], ["fe80::1%eth0", "fe80::1"], ["Example.COM", "example.com"]] as const) expect(plainHost(text), text).toBe(plain);
  expect([hostPort("https://a.test/x"), hostPort("ws://a.test"), hostPort("http://[::1]:8080/"), hostPort("http://2130706433:81/")]).toEqual(["a.test:443", "a.test:80", "::1:8080", "127.0.0.1:81"]);
});
