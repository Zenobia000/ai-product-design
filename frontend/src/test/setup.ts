import "@testing-library/jest-dom/vitest";
import { cleanup, configure } from "@testing-library/react";
import { afterAll, afterEach, beforeAll } from "vitest";
import { server } from "./server";

// 預設只等 1 秒；機器忙時，每個檔案第一次載入頁面就會超過。
configure({ asyncUtilTimeout: 5000 });

// jsdom 沒有實作 <dialog> 的開關
if (typeof HTMLDialogElement !== "undefined") HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) { this.open = true; };
if (typeof HTMLDialogElement !== "undefined") HTMLDialogElement.prototype.close ??= function (this: HTMLDialogElement) { this.open = false; };

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
// 頁面當掉時 react-router 只印訊息、換成錯誤畫面（有沒有自訂錯誤頁，訊息不同），沒斷言到的測試會照樣通過；這裡讓它失敗。
const crashes: string[] = [];
for (const method of ["error", "warn"] as const) {
  const log = console[method].bind(console);
  console[method] = (...args: unknown[]) => {
    const text = args.map(String).join(" ");
    if (/React Router (default ErrorBoundary|caught the following error)/.test(text)) crashes.push(text);
    log(...args);
  };
}
afterEach(() => {
  cleanup();
  server.resetHandlers();
  const found = crashes.splice(0);
  if (found.length) throw new Error(`畫面有未處理的錯誤：${found[0]}`);
});
afterAll(() => server.close());

// jsdom 的 AbortSignal 不被 Node 的 Request 接受，react-router 的 navigate() 會因此丟 TypeError。測試裡拿掉 signal。
const NativeRequest = globalThis.Request;
globalThis.Request = class extends NativeRequest {
  constructor(input: RequestInfo | URL, init?: RequestInit) {
    super(input, init?.signal ? { ...init, signal: null } : init);
  }
};
