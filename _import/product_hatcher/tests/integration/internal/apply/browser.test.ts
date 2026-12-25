// /internal/files/apply 用真的 Chromium：套用、檢查、前後截圖，zip 進、zip 出。
import { readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { strToU8, unzipSync, zipSync } from "fflate";
import { afterAll, beforeEach, expect, onTestFinished, test } from "vitest";
import { buildApp } from "../../../../src/server/app.ts";
import { loadConfig } from "../../../../src/server/config.ts";
import { sha256 } from "../../../../src/shared/derive.ts";
import type { ApplyResponse } from "../../../../src/shared/generated/internal.schema.d.ts";
import { AUTH } from "../../../fixtures/tokens.ts";
import { noBrowsersLeft } from "../../browser/support.ts";
import { tempDir } from "../../server/helpers.ts";

const leftovers = () => readdirSync(tmpdir()).filter((name) => name.startsWith("uxt-apply-"));
let earlier: string[];
beforeEach(() => { earlier = leftovers(); });
afterAll(noBrowsersLeft, 120_000);

const FILES: Record<string, string | Uint8Array> = {
  "index.html": "<!doctype html><meta charset=utf-8><title>圖書館</title><link rel=stylesheet href=style.css><h1>預約</h1><a href=about.html>關於</a><script src=app.js></script>",
  "about.html": "<!doctype html><meta charset=utf-8><title>關於</title><link rel=stylesheet href=style.css><p>關於我們</p>",
  "plain.html": "<!doctype html><meta charset=utf-8><title>無關</title><p>無關</p>",
  "style.css": "h1 { color: black }\r\np { color: black }\r\n", "app.js": "document.title += '。';", "logo.bin": new Uint8Array([0, 1, 2, 255]),
};
async function apply(edits: object[]): Promise<ApplyResponse> {
  const dir = tempDir(), app = await buildApp({ config: loadConfig({ ...process.env, UXT_DATA_DIR: `${dir}/data`, UXT_SECRETS_DIR: `${dir}/keys` }) });
  onTestFinished(() => app.close());
  const archive = Buffer.from(zipSync(Object.fromEntries(Object.entries(FILES).map(([k, v]) => [k, typeof v === "string" ? strToU8(v) : v])))).toString("base64");
  const response = await app.inject({ method: "POST", url: "/internal/files/apply", headers: { ...AUTH, host: "127.0.0.1:4310" }, payload: { archive, entryHtml: "index.html", edits: edits.map((e) => ({ planItemId: "pit_01", ...e })) } });
  expect(response.statusCode, response.body.slice(0, 500)).toBe(200);
  expect(leftovers().filter((x) => !earlier.includes(x))).toEqual([]);
  return response.json();
}

test("套用成功：只改列出的檔案，其餘一字不差，附前後截圖", { timeout: 300_000 }, async () => {
  const done = await apply([{ path: "index.html", oldText: "<h1>預約</h1>", newText: "<h1>預約座位</h1>" }, { path: "style.css", oldText: "h1 { color: black }\np", newText: "h1 { color: red }\np" }]);
  expect(done.checks.map((c) => [c.name, c.status])).toEqual(["syntax", "resources", "launch", "original_unchanged", "within_scope"].map((n) => [n, "passed"]));
  expect(done.status).toBe("ready");
  const out = unzipSync(Buffer.from(done.archive!, "base64")), text = (path: string) => Buffer.from(out[path]!).toString("utf8");
  expect(Object.keys(out).sort()).toEqual(Object.keys(FILES).sort());
  expect(text("index.html")).toContain("<h1>預約座位</h1>");
  expect(text("style.css")).toBe("h1 { color: red }\r\np { color: black }\r\n"); // 換行保持原樣
  for (const path of ["about.html", "plain.html", "app.js", "logo.bin"]) expect(Buffer.from(out[path]!).equals(Buffer.from(FILES[path]!)), path).toBe(true);
  expect(done.files.map((f) => f.path)).toEqual(["index.html", "style.css"]);
  for (const f of done.files) expect(f.afterSha256).toBe(sha256(Buffer.from(out[f.path]!)));
  // 入口頁，以及引用了已改樣式的頁面；無關的頁面不拍。
  expect(done.comparisons.map((c) => [c.pagePath, c.role, c.visualChange])).toEqual([["index.html", "entry", "changed"], ["about.html", "affected", "same"]]);
  for (const c of done.comparisons) for (const side of [c.before!, c.after!]) expect(sha256(Buffer.from(side.data, "base64"))).toBe(side.sha256);
});

test("修改後網頁出錯、少了檔案：回 failed 與原因，不回傳壓縮檔", { timeout: 300_000 }, async () => {
  const done = await apply([{ path: "app.js", oldText: "document.title += '。';", newText: "noSuchThing();" }, { path: "index.html", oldText: "href=style.css", newText: "href=gone.css" }]);
  expect(done).toMatchObject({ status: "failed", archive: null, comparisons: [] });
  expect(done.checks.filter((c) => c.status === "failed").map((c) => c.name)).toEqual(["resources", "launch"]);
  expect(done.checks.find((c) => c.name === "launch")!.message).toContain("noSuchThing");
});
