import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { addFiles, NO_ATTACHMENTS } from "../../shared/ui/Attachments";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";

describe("首頁", () => {
  it("沒有輸入時送出停用；送出後進反問頁，不帶 external_ok", async () => {
    let body: unknown;
    server.use(http.post("/api/projects", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({ id: "demo-discovery" }, { status: 201 });
    }));
    const { router } = renderApp("/");
    expect(screen.getByRole("button", { name: "送出" })).toBeDisabled();
    await userEvent.type(screen.getByRole("textbox", { name: "你的想法" }), "記帳工具{Enter}");
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-discovery/discovery/intake"));
    expect(body).toEqual({ idea: "記帳工具", options: { validation: "on" } });
  });
  it("建立失敗時文字保留", async () => {
    server.use(http.post("/api/projects", () => HttpResponse.json({ detail: "x" }, { status: 500 })));
    renderApp("/");
    await userEvent.type(screen.getByRole("textbox", { name: "你的想法" }), "記帳工具{Enter}");
    expect(await screen.findByRole("alert")).toHaveTextContent("建立失敗，請再試一次");
    expect(screen.getByRole("textbox", { name: "你的想法" })).toHaveValue("記帳工具");
  });
  it("不合格的附件指出檔名與原因", async () => {
    const r = await addFiles(NO_ATTACHMENTS, [new File(["x"], "訪談.mp3", { type: "audio/mpeg" })]);
    expect(r.error).toContain("訪談.mp3");
    expect(r.value.files).toHaveLength(0);
  });
});
