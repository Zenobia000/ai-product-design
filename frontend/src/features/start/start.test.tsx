import { act, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";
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
  it("支援語音時：沒內容不顯示送出；聽寫接在後面，送出前停止聽", async () => {
    let recognition: FakeRecognition | undefined;
    const stopped = vi.fn();
    class FakeRecognition {
      onresult: ((e: unknown) => void) | null = null;
      onend: (() => void) | null = null;
      onerror: ((e: { error: string }) => void) | null = null;
      start() { recognition = this; }
      stop() { stopped(); this.onend?.(); }
      abort() {}
    }
    vi.stubGlobal("SpeechRecognition", FakeRecognition);
    server.use(http.post("/api/projects", () => HttpResponse.json({ id: "demo-discovery" }, { status: 201 })));
    const user = userEvent.setup();
    const { router } = renderApp("/");
    expect(screen.queryByRole("button", { name: "送出" })).not.toBeInTheDocument();
    expect(screen.getByText("按一下開始說")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "開始語音輸入" }));
    expect(screen.getByText("正在聽…再按一下停止")).toBeInTheDocument();
    act(() => recognition!.onresult!({ resultIndex: 0, results: [Object.assign([{ transcript: "記帳工具" }], { isFinal: true })] }));
    expect(screen.getByRole("textbox", { name: "你的想法" })).toHaveValue("記帳工具");
    await user.click(screen.getByRole("button", { name: "送出" }));
    expect(stopped).toHaveBeenCalled();
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-discovery/discovery/intake"));
    vi.unstubAllGlobals();
  });
  it("帶著原文字回首頁時填進輸入框", async () => {
    const { router } = renderApp("/projects");
    await act(() => router.navigate("/", { state: { idea: "記帳工具" } }));
    expect(await screen.findByRole("textbox", { name: "你的想法" })).toHaveValue("記帳工具");
  });
  it("附件鈕按下才出現附加方式", async () => {
    const user = userEvent.setup();
    renderApp("/");
    expect(screen.queryByRole("button", { name: "附網址" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "加入附件" }));
    expect(screen.getByRole("button", { name: "附網址" })).toBeInTheDocument();
  });
  it("不合格的附件指出檔名與原因", async () => {
    const r = await addFiles(NO_ATTACHMENTS, [new File(["x"], "訪談.mp3", { type: "audio/mpeg" })]);
    expect(r.error).toContain("訪談.mp3");
    expect(r.value.files).toHaveLength(0);
  });
});
