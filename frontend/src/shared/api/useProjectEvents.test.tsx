import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { act, renderHook } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import type { ReactNode } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { server } from "../../test/server";
import { RECONNECT_MS, useProjectEvents } from "./useProjectEvents";

class FakeSource {
  static all: FakeSource[] = [];
  readyState = 0;
  closed = false;
  onopen: (() => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(readonly url: string) { FakeSource.all.push(this); }
  addEventListener() {}
  close() { this.closed = true; this.readyState = 2; }
}

function setup() {
  FakeSource.all = [];
  vi.stubGlobal("EventSource", FakeSource);
  let flow: number | null = 7;
  server.use(http.get("/api/projects/:pid/flow", () => (flow === null ? new HttpResponse(null, { status: 500 }) : HttpResponse.json({ last_event_id: flow }))));
  const client = new QueryClient();
  const refresh = vi.spyOn(client, "invalidateQueries");
  const hook = renderHook(() => useProjectEvents("p1"), { wrapper: ({ children }: { children: ReactNode }) => <QueryClientProvider client={client}>{children}</QueryClientProvider> });
  return { hook, refresh, backend: (next: number | null) => { flow = next; } };
}
const wait = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms); });
const source = (i: number) => FakeSource.all[i]!;
const fail = (i: number, readyState: number) => act(() => { source(i).readyState = readyState; source(i).onerror!(); });

afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

describe("useProjectEvents", () => {
  it("連線被永久關閉：後端回來後重開並重讀專案", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    const { hook, refresh, backend } = setup();
    await vi.waitFor(() => expect(FakeSource.all).toHaveLength(1));
    backend(null);
    fail(0, 2);
    expect(hook.result.current).toBe("reconnecting");
    await wait(RECONNECT_MS * 2 + 100);
    expect(FakeSource.all).toHaveLength(1); // 後端還沒回來，不連
    backend(9);
    await wait(RECONNECT_MS + 100);
    await vi.waitFor(() => expect(FakeSource.all).toHaveLength(2));
    expect(source(1).url).toBe("/api/projects/p1/events?last_event_id=9");
    refresh.mockClear();
    act(() => source(1).onopen!());
    expect(hook.result.current).toBe("live");
    expect(refresh).toHaveBeenCalledWith({ queryKey: ["project", "p1"] });
  });

  it("瀏覽器自己會重試時不另開；離開頁面後不再重連", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    const { hook } = setup();
    await vi.waitFor(() => expect(FakeSource.all).toHaveLength(1));
    fail(0, 0);
    await wait(RECONNECT_MS + 100);
    expect(FakeSource.all).toHaveLength(1);
    fail(0, 2);
    hook.unmount();
    await wait(RECONNECT_MS * 2);
    expect(FakeSource.all).toHaveLength(1);
  });
});
