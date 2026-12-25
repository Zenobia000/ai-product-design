/** 每一頁吃真回應：型別或欄位對不上時，這裡會先壞。 */
import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";
import real from "./real.json";

const PAGES = [
  ["confirm_brief", "intake", "就照這樣開始"],
  ["select_pain", "pains", /採納/],
  ["debate_decide", "debate", "用問卷驗證假設"],
  ["expert_decide", "gap", "下載問卷並往下"],
  ["evidence", "evidence", "採納結論"],
  ["select_mvp", "concept", "開始設計介面"],
  ["select_style", "style", "做成原型"],
  ["trial", "prototype", "送去測試"],
] as const;

describe("真回應", () => {
  it.each(PAGES)("%s：%s 頁出現決定卡", async (gate, page, action) => {
    renderApp(`/projects/real-${gate}/discovery/${page}`);
    expect(await screen.findByRole("button", { name: action })).toBeInTheDocument();
    expect(screen.queryByText("這一步失敗了")).not.toBeInTheDocument();
    expect(screen.queryByText(/^讀不到/)).not.toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/undefined|\[object Object\]|NaN/);
    expect(real.gates[gate].snapshot.pending_checkpoint?.kind).toBe(gate);
  });
});
