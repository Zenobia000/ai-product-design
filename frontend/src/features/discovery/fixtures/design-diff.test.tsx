/** 設計稿比對清單 D6、D8、D11，用真回應驗。 */
import { screen } from "@testing-library/react";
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
    expect(await screen.findByText(/6 位模擬人設中，4 位選「只做同校面交」、1 位選「也要能寄送」、1 位中立$/)).toBeInTheDocument();
  });
  it("P06 立場變化和正反方分組一致", async () => {
    renderApp("/projects/real-debate_decide/discovery/debate?view=report");
    expect(await screen.findByText("立場變化：阿哲從反方移到正方；志明從反方移到中立；雅婷從中立移到正方", { exact: false })).toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/怡安從|從反對|從支持/);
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
    expect(screen.getByText("真人確認 0 項")).toBeInTheDocument();
    expect(screen.getByText(`還沒驗證 ${c.unverified.length} 處`)).toBeInTheDocument();
    expect(screen.queryByText(/段有內容・/)).not.toBeInTheDocument();
  });
});
