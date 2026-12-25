/** P11 送出修改後關卡消失、AI 開始重做：頁面不能當掉。 */
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import real from "./real.json";

describe("P11 關卡消失", () => {
  it("有 poc_version 時送出修改，頁面照常顯示原型與進度", async () => {
    const { snapshot, checkpoints } = real.gates.trial;
    const cp = checkpoints.find((c) => c.kind === "trial")!;
    let sent = false;
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json(sent
        ? { ...snapshot, id: "real-trial", status: "running", waiting_for: null, pending_checkpoint: null, pending_action: null, stages: snapshot.stages.map((s) => (s.key === "develop" ? { ...s, status: "running" } : s)) }
        : { ...snapshot, id: "real-trial" })),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, status: sent ? "decided" : "pending", context: { ...cp.context, poc_version: snapshot ? 4 : 0 } }])),
      http.post("/api/projects/:pid/checkpoints/:cid/decision", () => { sent = true; return HttpResponse.json({}, { status: 202 }); }),
    );
    renderApp("/projects/real-trial/discovery/prototype");
    await userEvent.click(await screen.findByRole("button", { name: "需要修改" }));
    await userEvent.type(screen.getByLabelText(/^要改什麼？/), "首頁字大一點");
    await userEvent.click(screen.getByRole("button", { name: "送出修改" }));
    await screen.findByText(/開發處理中/);
    expect(screen.queryByText(/Unexpected Application Error|出錯了/)).not.toBeInTheDocument();
    expect(screen.getByTitle(/原型 v\d+ 預覽/)).toBeInTheDocument();
  });
});

describe("P11 版本", () => {
  it("看舊版時提示目前版本，不配別版的驗收摘要；選單寫明狀態", async () => {
    const { snapshot, checkpoints } = real.gates.trial;
    const cp = checkpoints.find((c) => c.kind === "trial")!;
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...snapshot, id: "real-trial" })),
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([1, 2].map((version) => ({ type: "poc_build", version, created_at: "2026-12-25T00:00:00Z", stale: version === 2 })))),
      http.get("/api/projects/:pid/artifacts/:type", ({ request }) => HttpResponse.json({ ...real.artifacts.poc_build, version: Number(new URL(request.url).searchParams.get("version")), preview_url: "/demo-prototype.html" })),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, context: { ...cp.context, poc_version: 1 } }])),
    );
    renderApp("/projects/real-trial/discovery/prototype");
    expect(await screen.findByRole("option", { name: "v1（目前）" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "v2（已過期）" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "功能對照" })).toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText("版本"), "2");
    expect(screen.getByText("你在看 v2，目前用的是 v1")).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "功能對照" })).not.toBeInTheDocument();
    expect(screen.queryByText(/^驗收：/)).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "回到 v1" }));
    expect(screen.getByRole("region", { name: "功能對照" })).toBeInTheDocument();
  });
});
