import { screen, within } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import { mockProjects } from "../../../mocks/handlers";
import { testRun } from "../../testing/fixtures";

const upload = mockProjects.find((p) => p.id === "demo-upload")!;
const open = (phase: string, runs: ReturnType<typeof testRun>[], revisions: object[] = []) => {
  server.use(
    http.get("/api/projects/:pid", () => HttpResponse.json({ ...upload, id: "o1", phase, pending_action: null })),
    http.get("/api/projects/:pid/flow", () => HttpResponse.json({ phase, actions: [] })),
    http.get("/api/projects/:pid/testing/runs", () => HttpResponse.json(runs)),
    http.get("/api/projects/:pid/iteration/revisions", () => HttpResponse.json(revisions)),
  );
  renderApp("/projects/o1");
};
const run = (id: string, status: "completed" | "stopped" | "failed") => ({ ...testRun("run_demo-completed"), id, status });

describe("專案總覽的內測", () => {
  it("後端給舊到新：新的排上面，編號和報告頁一致", async () => {
    open("testing", [run("first", "stopped"), run("second", "failed")]);
    const links = within(await screen.findByRole("region", { name: "內測" })).getAllByRole("link");
    expect(links.map((a) => [a.textContent, a.getAttribute("href")])).toEqual([["第 2 輪", "/projects/o1/testing/runs/second"], ["第 1 輪", "/projects/o1/testing/runs/first/report"]]);
  });

  it.each(["testing", "iteration"])("最近一輪已完成（%s）：直接看那份報告", async (phase) => {
    open(phase, [run("first", "failed"), run("second", "completed")]);
    expect(await screen.findByRole("link", { name: "看第 2 輪報告" })).toHaveAttribute("href", "/projects/o1/testing/runs/second/report");
  });

  it.each([
    ["completed", 2, "看改版結果", "revisions/2"], ["running", null, "看改版進度", "revising"], ["no_change", null, "看改版結果", "revising"],
  ])("改版比最近一輪內測新（%s）：到改版頁，不指回舊報告", async (status, to_version, label, page) => {
    const tested = { ...run("first", "completed"), created_at: "2026-12-26T01:00:00+00:00" };
    open("iteration", [tested], [{ status, to_version, created_at: "2026-12-26T02:00:00+00:00" }]);
    expect(await screen.findByRole("link", { name: label })).toHaveAttribute("href", `/projects/o1/iteration/${page}`);
    expect(screen.queryByRole("link", { name: /看第 \d+ 輪報告/ })).not.toBeInTheDocument();
  });

  it("改版後又測過一輪：看新的報告", async () => {
    open("iteration", [{ ...run("second", "completed"), created_at: "2026-12-26T03:00:00+00:00" }], [{ status: "completed", to_version: 2, created_at: "2026-12-26T02:00:00+00:00" }]);
    expect(await screen.findByRole("link", { name: "看第 1 輪報告" })).toBeInTheDocument();
  });

  it("最近一輪沒完成：照原本的下一步", async () => {
    open("testing", [run("first", "completed"), run("second", "failed")]);
    await screen.findByRole("link", { name: "第 2 輪" });
    expect(screen.getByRole("link", { name: "到人設與測試計畫" })).toBeInTheDocument();
  });
});
