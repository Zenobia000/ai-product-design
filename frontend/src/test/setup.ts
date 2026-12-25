import "@testing-library/jest-dom/vitest";
import { cleanup, configure } from "@testing-library/react";
import { afterAll, afterEach, beforeAll } from "vitest";
import { server } from "./server";

// 預設只等 1 秒；機器忙時，每個檔案第一次載入頁面就會超過。
configure({ asyncUtilTimeout: 5000 });

// jsdom 沒有實作 <dialog> 的開關
HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) { this.open = true; };
HTMLDialogElement.prototype.close ??= function (this: HTMLDialogElement) { this.open = false; };

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => { cleanup(); server.resetHandlers(); });
afterAll(() => server.close());

// jsdom 的 AbortSignal 不被 Node 的 Request 接受，react-router 的 navigate() 會因此丟 TypeError。測試裡拿掉 signal。
const NativeRequest = globalThis.Request;
globalThis.Request = class extends NativeRequest {
  constructor(input: RequestInfo | URL, init?: RequestInit) {
    super(input, init?.signal ? { ...init, signal: null } : init);
  }
};
