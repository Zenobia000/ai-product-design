// @ts-nocheck -- 只有這支測試要讀後端原始碼；前端的型別設定不含 Node。
import { readdirSync, readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { knownReason } from "./reasonText";

const backend = "../_import/idea2poc/backend/";
const read = (path) => readFileSync(backend + path, "utf8");

test("後端的每一種失敗原因，畫面都有自己的說法", () => {
  const all = [read("app/failure.py"), ...readdirSync(backend + "agents/common").filter((f) => f.endsWith(".py")).map((f) => read(`agents/common/${f}`))].join("\n");
  const plain = all.match(/^PLAIN = \{([\s\S]*?)^\}/m)?.[1] ?? "";
  const kinds = [...plain.matchAll(/^\s*"(\w+)":/gm), ...all.matchAll(/error_kind = "(\w+)"/g)].map((m) => m[1]);
  expect(kinds).toContain("rate_limit");
  expect([...new Set(kinds)].filter((k) => !knownReason(k))).toEqual([]);
});
