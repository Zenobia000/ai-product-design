import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { expect, it } from "vitest";
import { server } from "../../test/server";
import { renderApp } from "../../test/renderApp";

const SRC = "http://prj_a-v2.localhost:4173/preview/prj_a/v2/";
const BASE = "allow-scripts allow-forms allow-same-origin";

// 專案還沒讀到時整頁只有骨架，不會有預覽框
it.each([["0to1", `${BASE} allow-downloads`, "clipboard-write"], ["1to100", BASE, null]])("P18：%s 專案的預覽框權限", async (mode, sandbox, allow) => {
  server.use(
    http.get("/api/projects/:pid", ({ params }) =>
      HttpResponse.json({ id: params.pid, title: "範例", mode, phase: "iteration", stages: [], status_label: "改版", updated_at: "2026-12-25T09:00:00Z" })),
    http.get("/api/projects/:pid/versions", () => HttpResponse.json([
      { version: 2, source: "revision", revision_id: "rev_demo-1", preview_url: SRC, download_url: SRC, stale: false, created_at: "2026-12-25T09:00:00Z" },
    ])),
  );
  renderApp("/projects/demo-direct/iteration/revisions/2");
  const frame = await screen.findByTitle("v2 預覽");
  expect(frame.getAttribute("sandbox")).toBe(sandbox);
  expect(frame.getAttribute("allow")).toBe(allow);
});
