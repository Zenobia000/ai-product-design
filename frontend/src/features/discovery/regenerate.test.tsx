/** 重新產生：用真回應加上 docs/06_api/MVP-regenerate-steps.md 定義的欄位當假後端。 */
import { act, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import real from "./fixtures/real.json";

const PID = "real-select_pain";
const gate = real.gates.select_pain.checkpoints.find((c) => c.kind === "select_pain")!;
const checkpoints = (extra: object, id = gate.id) =>
  http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...gate, id, context: { ...gate.context, ...extra } }]));
const preview = (body: object) => http.get("/api/projects/:pid/checkpoints/:cid/regenerate-preview", () =>
  HttpResponse.json({ estimated_cost_usd: null, remaining_usd: 5, will_mark_stale: [], blocked_reason: null, ...body }));
const open = () => renderApp(`/projects/${PID}/discovery/pains`);

describe("重新產生", () => {
  it("後端沒給 attempt 就沒有按鈕", async () => {
    open();
    await screen.findByRole("button", { name: /採納/ });
    expect(screen.queryByRole("button", { name: "重新產生痛點" })).not.toBeInTheDocument();
  });

  it("過去花費是 0 時寫預估不到一美分，不寫 0", async () => {
    server.use(checkpoints({ attempt: 1 }), preview({ estimated_cost_usd: 0 }));
    open();
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    expect(await within(screen.getByRole("dialog")).findByText("會花費 AI 額度，預估不到 US$0.01")).toBeInTheDocument();
  });

  it("說明必填；沒有預估時寫沒有可參考的花費；送出說明", async () => {
    let body: unknown;
    server.use(checkpoints({ attempt: 1 }), preview({}),
      http.post("/api/projects/:pid/checkpoints/:cid/regenerate", async ({ request }) => { body = await request.json(); return HttpResponse.json({}, { status: 202 }); }));
    open();
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    expect(screen.getByText("對這頁的結果不滿意，按標題旁的「重新產生」。")).toBeInTheDocument();
    const dialog = within(screen.getByRole("dialog"));
    expect(await dialog.findByText("會花費 AI 額度，沒有過去的花費可以參考")).toBeInTheDocument();
    expect(dialog.queryByText(/依舊版產生/)).not.toBeInTheDocument();
    expect(dialog.getByRole("button", { name: "重新產生" })).toBeDisabled();
    await userEvent.type(dialog.getByLabelText(/^要怎麼改？/), "多找學生的意見");
    await userEvent.click(dialog.getByRole("button", { name: "重新產生" }));
    await waitFor(() => expect(body).toEqual({ note: "多找學生的意見" }));
  });

  it("影響讀不到就不能送出", async () => {
    server.use(checkpoints({ attempt: 1 }), http.get("/api/projects/:pid/checkpoints/:cid/regenerate-preview", () => HttpResponse.json({}, { status: 500 })));
    open();
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    const dialog = within(screen.getByRole("dialog"));
    expect(await dialog.findByRole("button", { name: "再試一次" })).toBeInTheDocument();
    expect(dialog.getByRole("button", { name: "重新產生" })).toBeDisabled();
  });

  it("失敗時說明舊結果沒動，再試一次帶入上次的說明", async () => {
    server.use(checkpoints({ attempt: 2, regen_failure: { kind: "refused", note: "換一批" } }), preview({ estimated_cost_usd: 0.5, will_mark_stale: ["design_spec"] }));
    open();
    expect(await screen.findByText("AI 不處理這個說明，請換個說法")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /採納/ })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "再試一次" }));
    const dialog = within(screen.getByRole("dialog"));
    expect(dialog.getByLabelText(/^要怎麼改？/)).toHaveValue("換一批");
    expect(await dialog.findByText("會花費 AI 額度，預估 US$0.50")).toBeInTheDocument();
    expect(dialog.getByText("這些結果會標成「依舊版產生」：設計方案")).toBeInTheDocument();
  });

  it("程式錯誤不寫成模型失敗", async () => {
    server.use(checkpoints({ attempt: 2, regen_failure: { kind: "bug", message: "KeyError: 'x'", note: "a" } }));
    open();
    expect(await screen.findByText("系統出錯，沒有重新產生")).toBeInTheDocument();
    expect(screen.queryByText(/KeyError/)).not.toBeInTheDocument();
  });

  it("到上限：舊結果可決定，調高上限後帶原說明再做一次", async () => {
    const sent: unknown[] = [];
    server.use(checkpoints({ attempt: 2, regen_failure: { kind: "budget", note: "加上面交" } }),
      http.post("/api/projects/:pid/budget", async ({ request }) => { sent.push(await request.json()); return HttpResponse.json({}, { status: 200 }); }),
      http.post("/api/projects/:pid/checkpoints/:cid/regenerate", async ({ request }) => { sent.push(await request.json()); return HttpResponse.json({}, { status: 202 }); }));
    open();
    expect(await screen.findByText("花費到上限，這次沒有重新產生")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /採納/ })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "調高上限" }));
    const dialog = within(screen.getByRole("dialog"));
    expect(dialog.getByText("你的說明：加上面交")).toBeInTheDocument();
    expect(sent).toEqual([]);
    await userEvent.type(dialog.getByLabelText("新的上限（US$）"), "99");
    await userEvent.click(dialog.getByRole("button", { name: "調高並重新產生" }));
    await waitFor(() => expect(sent).toEqual([{ limit_usd: 99 }, { note: "加上面交" }]));
  });

  it("重做中顯示說明與上一次的結果，沒有決定卡", async () => {
    const snap = real.gates.select_pain.snapshot;
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...snap, id: PID, status: "running", waiting_for: null, pending_checkpoint: null, pending_action: null, regenerating: { kind: "select_pain", note: "多找學生" } })),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...gate, status: "decided", superseded: true }])),
    );
    open();
    expect(await screen.findByText("你的說明：多找學生")).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "原文引用" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /採納|重新產生|重做這一步/ })).not.toBeInTheDocument();
  });
});

describe("P10 重新產生中", () => {
  it("顯示上一次的提案，不寫成還沒有", async () => {
    const { snapshot, checkpoints } = real.gates.select_style;
    const style = checkpoints.find((c) => c.kind === "select_style")!;
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...snapshot, id: "real-select_style", status: "running", waiting_for: null, pending_checkpoint: null, pending_action: null, regenerating: { kind: "select_style", note: "安靜一點", started_at: "2026-12-25T00:00:00Z" } })),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...style, status: "decided", superseded: true }])),
    );
    renderApp("/projects/real-select_style/discovery/style");
    expect(await screen.findByText("你的說明：安靜一點")).toBeInTheDocument();
    expect(screen.getByRole("region", { name: new RegExp(`提案 A ${style.options[0]!.label}`) })).toBeInTheDocument();
    expect(screen.queryByText("還沒有視覺提案")).not.toBeInTheDocument();
  });
});

describe("重新產生送出後", () => {
  it("換成新的把關點後，對話框不會自己再跳出來", async () => {
    let sent = false;
    server.use(
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json(sent
        ? [{ ...gate, status: "decided", superseded: true }, { ...gate, id: "cp_new", context: { ...gate.context, attempt: 2, regen_note: "換一批" } }]
        : [{ ...gate, context: { ...gate.context, attempt: 1 } }])),
      preview({ estimated_cost_usd: 0.003 }),
      http.post("/api/projects/:pid/checkpoints/:cid/regenerate", () => { sent = true; return HttpResponse.json({}, { status: 202 }); }),
    );
    open();
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    const dialog = within(screen.getByRole("dialog"));
    expect(await dialog.findByText("會花費 AI 額度，預估不到 US$0.01")).toBeInTheDocument();
    await userEvent.type(dialog.getByLabelText(/^要怎麼改？/), "換一批");
    await userEvent.click(dialog.getByRole("button", { name: "重新產生" }));
    expect(await screen.findByText("已依你的說明重新產生")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});

describe("調高上限再試之後", () => {
  it("換成新的把關點，舊的上限提示和對話框都要消失", async () => {
    let sent = false;
    server.use(
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json(sent
        ? [{ ...gate, status: "decided", superseded: true }, { ...gate, id: "cp_new", context: { ...gate.context, attempt: 2, regen_note: "加上面交" } }]
        : [{ ...gate, context: { ...gate.context, attempt: 1, regen_failure: { kind: "budget", note: "加上面交" } } }])),
      http.post("/api/projects/:pid/budget", () => HttpResponse.json({}, { status: 200 })),
      http.post("/api/projects/:pid/checkpoints/:cid/regenerate", () => { sent = true; return HttpResponse.json({}, { status: 202 }); }),
    );
    open();
    await userEvent.click(await screen.findByRole("button", { name: "調高上限" }));
    const dialog = within(screen.getByRole("dialog"));
    await userEvent.type(dialog.getByLabelText("新的上限（US$）"), "99");
    await userEvent.click(dialog.getByRole("button", { name: "調高並重新產生" }));
    expect(await screen.findByText("已依你的說明重新產生")).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(screen.queryByText("花費到上限，這次沒有重新產生")).not.toBeInTheDocument();
  });
});

describe("重新產生後的勾選", () => {
  /** 每按一次重新產生，換成下一張把關點（context 依序取自 after）。 */
  const run = async (...after: object[]) => {
    let sent = 0;
    server.use(
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([
        ...(sent ? [{ ...gate, status: "decided", superseded: true }] : []),
        sent ? { ...gate, id: `cp_new${sent}`, context: { ...gate.context, ...after[sent - 1] } } : { ...gate, context: { ...gate.context, attempt: 1 } },
      ])),
      preview({}),
      http.post("/api/projects/:pid/checkpoints/:cid/regenerate", () => { sent += 1; return HttpResponse.json({}, { status: 202 }); }),
    );
    open();
    const card = async () => within(await screen.findByRole("region", { name: /等你決定/ }));
    await userEvent.click((await card()).getAllByRole("checkbox")[0]!);
    await userEvent.type((await card()).getByLabelText(/^給下一步的補充/), "先顧學生");
    for (const [i, context] of after.entries()) {
      await userEvent.click(screen.getByRole("button", { name: "重新產生痛點" }));
      const dialog = within(screen.getByRole("dialog"));
      const note = dialog.getByLabelText(/^要怎麼改？/);
      await userEvent.clear(note);
      await userEvent.type(note, `第${i + 1}次`);
      await userEvent.click(await dialog.findByRole("button", { name: "重新產生" }));
      await screen.findByText("regen_failure" in context ? "重新產生沒有完成" : `你的說明：第${i + 1}次`);
    }
    return card();
  };

  it("失敗時勾選留著", async () => {
    const card = await run({ attempt: 1, regen_failure: { kind: "timeout", note: "第1次" } });
    expect(card.getAllByRole("checkbox")[0]).toBeChecked();
    expect(card.getByLabelText(/^給下一步的補充/)).toHaveValue("先顧學生");
  });

  it("成功時清空勾選，補充留著", async () => {
    const card = await run({ attempt: 2, regen_note: "第1次" });
    expect(card.getAllByRole("checkbox")[0]).not.toBeChecked();
    expect(card.getByLabelText(/^給下一步的補充/)).toHaveValue("先顧學生");
  });

  it("成功後不勾、再失敗：更早的勾選不會跑回來", async () => {
    const card = await run({ attempt: 2, regen_note: "第1次" }, { attempt: 2, regen_failure: { kind: "no_sources", note: "第2次" } });
    expect(card.getAllByRole("checkbox")[0]).not.toBeChecked();
    expect(screen.getByText("找不到可以引用的使用者意見，換個說明再試")).toBeInTheDocument();
  });

  it("說明超過上限不能送", async () => {
    server.use(checkpoints({ attempt: 1 }), preview({}));
    open();
    await userEvent.click(await screen.findByRole("button", { name: "重新產生痛點" }));
    const dialog = within(screen.getByRole("dialog"));
    await userEvent.click(dialog.getByLabelText(/^要怎麼改？/));
    await userEvent.paste("字".repeat(1001));
    expect(dialog.getByText("最多 1000 字，目前 1001 字")).toBeInTheDocument();
    expect(dialog.getByRole("button", { name: "重新產生" })).toBeDisabled();
  });
});

describe("換專案", () => {
  it("勾選和補充不會帶到另一個專案", async () => {
    const snap = real.gates.select_pain.snapshot;
    server.use(checkpoints({ attempt: 1 }), preview({}), http.get("/api/projects/:pid", ({ params }) => HttpResponse.json({ ...snap, id: params.pid as string })));
    const { router } = open();
    const card = async () => within(await screen.findByRole("region", { name: /等你決定/ }));
    await userEvent.click((await card()).getAllByRole("checkbox")[0]!);
    await userEvent.type((await card()).getByLabelText(/^給下一步的補充/), "先顧學生");
    await act(() => router.navigate("/projects/other/discovery/pains"));
    await waitFor(async () => expect((await card()).getByLabelText(/^給下一步的補充/)).toHaveValue(""));
    expect((await card()).getAllByRole("checkbox")[0]).not.toBeChecked();
  });
});
