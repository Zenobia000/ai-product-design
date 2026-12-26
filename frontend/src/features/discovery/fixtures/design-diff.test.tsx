/** 設計稿比對清單 D6、D8、D11，用真回應驗。 */
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { buildStages } from "../../../app/nav";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import real from "./real.json";

describe("設計稿差異", () => {
  it("D6 等確認原型時，「開發」是目前步驟", () => {
    const stages = buildStages(real.gates.trial.snapshot as never);
    expect(stages.find((s) => s.id === "develop")?.state).toBe("waiting");
  });
  it("D8 驗收條件逐條列出，超過 3 條收合", async () => {
    renderApp("/projects/real-select_pain/discovery/intake");
    const more = await screen.findByText(/^還有 \d+ 條$/);
    expect(more.closest("details")).not.toHaveAttribute("open");
  });
  it("D11 決定過的報告寫出當時的決定", async () => {
    renderApp("/projects/real-trial/discovery/debate?view=report");
    expect(await screen.findByText(/^當時的決定：/)).toBeInTheDocument();
  });
});

describe("設計稿差異（第二批）", () => {
  it("D9 決定卡選項不出現內部的來源分類", async () => {
    renderApp("/projects/real-select_pain/discovery/pains");
    await screen.findByRole("button", { name: /採納/ });
    expect(document.body.textContent).not.toMatch(/爬蟲|搜尋\d/);
  });
  it("D15 沒有本案資料時寫「還沒決定」", async () => {
    renderApp("/projects/real-expert_decide/discovery/gap");
    const table = await screen.findByRole("table");
    const ours = [...table.querySelectorAll("tbody tr")].map((row) => row.lastElementChild!.textContent);
    expect(ours.length).toBeGreaterThan(0);
    expect(new Set(ours)).toEqual(new Set(["還沒決定"]));
  });
});

describe("入口卡與立場變化（D7、D19）", () => {
  it("P06 入口卡數第 1 題最後一則發言的立場", async () => {
    renderApp("/projects/real-debate_decide/discovery/debate");
    expect(await screen.findByText(/6 位模擬人設中，4 位選「只做同校面交」、1 位選「也要能寄送」、1 位沒有選邊$/)).toBeInTheDocument();
  });
  it("P06 報告的最後一行和入口卡算法一致，不寫正反方", async () => {
    renderApp("/projects/real-debate_decide/discovery/debate?view=report");
    expect(await screen.findByText("最後：6 人中，4 人傾向「只做同校面交」、1 人傾向「也要能寄送」、1 人沒有選邊")).toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/正方|反方|支持方/);
  });
  it("P08 入口卡取已驗證、受訪者最多的結論", async () => {
    const finding = (id: string, status: string, respondent_count: number, statement: string) => ({ id, statement, stance: "refute", testimony_ids: [], respondent_count, status });
    server.use(http.get("/api/projects/:pid/real-evidence", () => HttpResponse.json({
      files: [], testimonies: [], empty: false, counts: { files: 1, respondents: 3, verified: 2, pending: 1 },
      findings: [finding("a", "pending_review", 9, "未驗證的"), finding("b", "verified", 1, "少數人的"), finding("c", "verified", 3, "記帳太花時間")],
    })));
    renderApp("/projects/demo-evidence/discovery/evidence");
    expect(await screen.findByText("「記帳太花時間」（反駁・真人 3 位）")).toBeInTheDocument();
  });
  it("P09 入口卡寫三個數字，摘要不重複未驗證數", async () => {
    renderApp("/projects/real-select_mvp/discovery/concept");
    const c = real.gates.select_mvp.concept;
    expect(await screen.findByText(`有研究依據 ${c.stats.research}／${c.stats.items} 項`)).toBeInTheDocument();
    expect(screen.getByText("還沒有列出要驗證的假設")).toBeInTheDocument();
    expect(screen.getByText(`還沒驗證 ${c.unverified.length} 處`)).toBeInTheDocument();
    expect(screen.queryByText(/段有內容・/)).not.toBeInTheDocument();
  });
});

describe("0→1 接真後端", () => {
  it("停在把關點時不給聊天輸入框", async () => {
    renderApp("/projects/real-select_pain/discovery/pains");
    await screen.findByRole("button", { name: /採納/ });
    expect(screen.queryByRole("button", { name: "傳送訊息" })).not.toBeInTheDocument();
    expect(screen.getByText("要改前面的步驟，到那一頁按「重做這一步」。")).toBeInTheDocument();
  });
  it("P04 可以要求修改需求，送出 revise 與說明", async () => {
    let body: unknown;
    server.use(http.post("/api/projects/:pid/checkpoints/:cid/decision", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({ detail: { code: "run_active", message: "已經有一輪內測在執行" } }, { status: 409 });
    }));
    renderApp("/projects/real-confirm_brief/discovery/intake");
    await userEvent.click(await screen.findByRole("button", { name: "需要修改" }));
    await userEvent.type(screen.getByLabelText("要改什麼？"), "只做同校");
    await userEvent.click(screen.getByRole("button", { name: "送出修改" }));
    expect(await screen.findByText("已經有一輪內測在執行")).toBeInTheDocument();
    expect(body).toEqual({ option_ids: ["revise"], text: "只做同校" });
  });
});

describe("改版途中要重新決定", () => {
  it("網址沒帶 from=revising，決定完一樣回改版頁", async () => {
    const snap = real.gates.select_style.snapshot;
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...snap, id: "real-select_style", phase: "iteration" })),
      http.post("/api/projects/:pid/checkpoints/:cid/decision", () => HttpResponse.json({}, { status: 202 })),
    );
    const { router } = renderApp("/projects/real-select_style/discovery/style");
    await userEvent.click((await screen.findAllByRole("radio"))[0]!);
    await userEvent.click(screen.getByRole("button", { name: "做成原型" }));
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects/real-select_style/iteration/revising"));
  });
});

describe("決定卡的說明欄", () => {
  it("P06 寫的補充會跟決定一起送出", async () => {
    let body: { text?: string } = {};
    server.use(http.post("/api/projects/:pid/checkpoints/:cid/decision", async ({ request }) => {
      body = (await request.json()) as typeof body;
      return HttpResponse.json({}, { status: 202 });
    }));
    renderApp("/projects/real-debate_decide/discovery/debate?view=report");
    await userEvent.type(await screen.findByLabelText(/^給下一步的補充/), "先看賣家");
    await userEvent.click(within(screen.getByRole("group", { name: "哪些假設要排進驗證？" })).getAllByRole("checkbox")[0]!);
    await userEvent.click(screen.getByRole("button", { name: "用問卷驗證假設" }));
    await waitFor(() => expect(body.text).toBe("先看賣家"));
  });
});

describe("右欄指路與 P11", () => {
  const trial = real.gates.trial.snapshot;
  it("AI 處理中不出現那句話", async () => {
    const snap = real.gates.select_pain.snapshot;
    server.use(http.get("/api/projects/:pid", () => HttpResponse.json({
      ...snap, id: "real-select_pain", status: "running", waiting_for: null,
      stages: snap.stages.map((x) => (x.key === "research" ? { ...x, status: "running" } : x)),
    })));
    renderApp("/projects/real-select_pain/discovery/pains");
    await screen.findByText(/研究處理中/);
    expect(screen.queryByText(/按決定卡的|重做這一步」/)).not.toBeInTheDocument();
  });
  it("P04 指向決定卡的「需要修改」", async () => {
    renderApp("/projects/real-confirm_brief/discovery/intake");
    expect(await screen.findByText("想修改，按決定卡的「需要修改」。")).toBeInTheDocument();
  });
  it("P07 沒有說明欄，只說怎麼改前面的步驟", async () => {
    renderApp("/projects/real-expert_decide/discovery/gap");
    expect(await screen.findByText("要改前面的步驟，到那一頁按「重做這一步」。")).toBeInTheDocument();
  });
  it("已有內測報告時，P11 改導去改版方案，不送 revise", async () => {
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...trial, id: "real-trial", phase: "iteration" })),
      http.get("/api/projects/:pid/flow", () => HttpResponse.json({ phase: "iteration", actions: ["propose"] })),
    );
    const { router } = renderApp("/projects/real-trial/discovery/prototype");
    const go = await screen.findByRole("button", { name: "依內測報告修改" });
    expect(screen.queryByRole("button", { name: "需要修改" })).not.toBeInTheDocument();
    await userEvent.click(go);
    expect(router.state.location.pathname).toBe("/projects/real-trial/iteration/proposals");
  });
  it("停在花費上限的是結案時，原型頁的暫停卡先說會結案，也可以放棄", async () => {
    let job = "paused_budget";
    const prd = () => HttpResponse.json({ version: 0, status: "none", job: { status: job } });
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...trial, id: "real-trial", phase: "iteration", paused: job === "idle" ? null : { reason: "budget_exceeded", limit_usd: 1, spent_usd: 1.2 } })),
      http.get("/api/projects/:pid/iteration/closing-prd", prd),
      http.post("/api/projects/:pid/iteration/closing-prd/cancel", () => { job = "idle"; return prd(); }),
    );
    const { router } = renderApp("/projects/real-trial/discovery/prototype");
    expect(await screen.findByText("調高上限後會接著產生 PRD 並結案。")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "調高上限並繼續" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "放棄這次結案" }));
    expect(await screen.findByText("已放棄這次結案，專案還沒結案")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "放棄這次結案" })).not.toBeInTheDocument();
    expect(router.state.location.pathname).toBe("/projects/real-trial/discovery/prototype");
  });
  it("停下的不是結案時，暫停卡不提結案", async () => {
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...trial, id: "real-trial", phase: "iteration", paused: { reason: "budget_exceeded", limit_usd: 1, spent_usd: 1.2 } })),
      http.get("/api/projects/:pid/iteration/closing-prd", () => HttpResponse.json({ version: 0, status: "none", job: { status: "idle" } })),
    );
    renderApp("/projects/real-trial/discovery/prototype");
    expect(await screen.findByRole("button", { name: "調高上限並繼續" })).toBeInTheDocument();
    expect(screen.queryByText(/接著產生 PRD/)).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "放棄這次結案" })).not.toBeInTheDocument();
  });
  it("進了改版階段但還沒有報告可依：仍可在原型頁直接寫", async () => {
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ ...trial, id: "real-trial", phase: "iteration" })),
      http.get("/api/projects/:pid/flow", () => HttpResponse.json({ phase: "iteration", actions: ["generate_personas", "back"] })),
    );
    renderApp("/projects/real-trial/discovery/prototype");
    expect(await screen.findByRole("button", { name: "需要修改" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "依內測報告修改" })).not.toBeInTheDocument();
  });
  it.each([["testing", "/projects/real-trial/iteration/revising"], ["discovery", "/projects/real-trial/discovery/prototype"]])(
    "在原型頁送出修改（%s 階段）後到 %s", async (phase, path) => {
      let sent = false;
      server.use(
        http.get("/api/projects/:pid", () => HttpResponse.json({ ...trial, id: "real-trial", phase })),
        http.get("/api/projects/:pid/flow", () => HttpResponse.json({ phase, actions: [] })),
        http.post("/api/projects/:pid/checkpoints/:cid/decision", () => { sent = true; return HttpResponse.json({}, { status: 202 }); }),
      );
      const { router } = renderApp("/projects/real-trial/discovery/prototype");
      await userEvent.click(await screen.findByRole("button", { name: "需要修改" }));
      await userEvent.type(screen.getByLabelText(/要改什麼/), "搜尋放最上面");
      await userEvent.click(screen.getByRole("button", { name: "送出修改" }));
      await waitFor(() => expect(sent).toBe(true));
      await waitFor(() => expect(router.state.location.pathname).toBe(path));
    });
  it("預設顯示流程所在的版本，不是編號最大的", async () => {
    const cp = real.gates.trial.checkpoints.find((c) => c.kind === "trial")!;
    server.use(
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([1, 2, 3].map((version) => ({ type: "poc_build", version, created_at: "2026-12-25T00:00:00Z" })))),
      http.get("/api/projects/:pid/artifacts/:type", ({ request }) => {
        const version = Number(new URL(request.url).searchParams.get("version"));
        return HttpResponse.json({ ...real.artifacts.poc_build, version, preview_url: "/demo-prototype.html" });
      }),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, context: { ...cp.context, poc_version: 1 } }])),
    );
    renderApp("/projects/real-trial/discovery/prototype");
    expect(await screen.findByTitle("原型 v1 預覽")).toBeInTheDocument();
  });
});
