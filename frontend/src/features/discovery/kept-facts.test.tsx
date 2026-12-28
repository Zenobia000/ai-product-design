/** 後端有存、畫面曾經漏掉的資料：競品來源、確認後的假設。 */
import { screen, within } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import real from "./fixtures/real.json";

const gap = real.artifacts.gap_questionnaire;
const serve = (over: object) => server.use(http.get("/api/projects/:pid/artifacts/gap_questionnaire", () => HttpResponse.json({ ...gap, ...over })));
const table = async () => within(within(await screen.findByRole("region", { name: "競品比較表" })).getByRole("table"));

describe("競品比較表", () => {
  it("有來源的競品可以點開，沒有來源的標 AI 推測", async () => {
    renderApp("/projects/real-expert_decide/discovery/gap");
    const t = await table();
    expect(t.getByRole("link", { name: "示範拍賣 App" })).toHaveAttribute("href", "https://example.com/mock/app-1");
    expect(t.queryByRole("link", { name: "蝦皮" })).not.toBeInTheDocument();
    expect(within(t.getByRole("columnheader", { name: /蝦皮/ })).getByText("AI 推測")).toBeInTheDocument();
    expect(within(t.getByRole("columnheader", { name: /示範拍賣 App/ })).queryByText("AI 推測")).not.toBeInTheDocument();
  });

  it("來源不是網頁網址就不做成連結", async () => {
    serve({ competitor_meta: [{ name: "蝦皮", url: "ftp://example.com/x", ai_inferred: false }] });
    renderApp("/projects/real-expert_decide/discovery/gap");
    expect((await table()).queryByRole("link")).not.toBeInTheDocument();
  });

  it("舊資料一列一個競品，畫面仍對到正確的功能和競品", async () => {
    serve({ matrix: { features: ["功能一", "功能二", "功能三"], competitors: ["甲", "乙"], cells: [["has", "unknown", "partial"], ["unknown", "has", "unknown"]] } });
    renderApp("/projects/real-expert_decide/discovery/gap");
    const t = await table();
    const row = (name: string) => within(t.getByRole("rowheader", { name }).closest("tr")!).getAllByRole("cell").slice(0, 2).map((c) => c.textContent);
    expect(row("功能一")).toEqual(["✓ 有", "未知"]);
    expect(row("功能二")).toEqual(["未知", "✓ 有"]);
    expect(row("功能三")).toEqual(["◐ 部分", "未知"]);
  });
});

it("需求確認後，假設和判定條件還在，並標明來源", async () => {
  renderApp("/projects/real-select_pain/discovery/intake");
  const draft = within(await screen.findByRole("region", { name: "需求草稿" }));
  for (const a of real.artifacts.idea_brief.assumptions) expect(await draft.findByText(a.text)).toBeInTheDocument();
  const rule = draft.getByText("判定條件").parentElement!;
  expect(within(rule).getByText("AI 推測")).toBeInTheDocument();
  expect(within(draft.getByText("商業假設").parentElement!).getByText("確認時沒有填")).toBeInTheDocument();
});
