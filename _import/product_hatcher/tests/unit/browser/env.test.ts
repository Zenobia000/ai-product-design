import { expect, test } from "vitest";
import { browserEnv } from "../../../src/server/browser/env.ts";

const SECRETS = { ANTHROPIC_API_KEY: "k", UXT_INTERNAL_TOKEN: "t", UXT_BACKEND_TOKEN: "b", UXT_DATA_DIR: "d", AWS_SECRET_ACCESS_KEY: "a", NODE_OPTIONS: "--inspect", HTTP_PROXY: "http://user:pw@proxy", LD_PRELOAD: "x.so" };

test("瀏覽器只拿到列出的環境變數；金鑰、token 與其他設定都不傳", () => {
  expect(browserEnv({ ...SECRETS, PATH: "/bin", HOME: "/home/node", LANG: "C" }, "linux")).toEqual({ PATH: "/bin", HOME: "/home/node", LANG: "zh_TW.UTF-8", LANGUAGE: "zh_TW" });
  // Windows 的變數名稱不分大小寫。
  expect(browserEnv({ ...SECRETS, Path: "C:\\Windows", SYSTEMROOT: "C:\\Windows", TEMP: undefined, home: "x" }, "win32")).toEqual({ Path: "C:\\Windows", SYSTEMROOT: "C:\\Windows" });
});
