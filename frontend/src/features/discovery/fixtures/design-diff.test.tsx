/** 設計稿比對清單 D6、D8、D11，用真回應驗。 */
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { buildStages } from "../../../app/nav";
import { renderApp } from "../../../test/renderApp";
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
