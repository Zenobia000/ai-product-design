import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";
import real from "../fixtures/real.json";

it("P05 分開寫出引文、AI 延伸的推測，以及需求裡列了但沒有佐證的痛點", async () => {
  const cp = real.gates.select_pain.checkpoints.find((c) => c.kind === "select_pain")!;
  const quotes = [{ quote: "上面沒有提到", url: "https://example.com/1", source_type: "搜尋" }];
  const pain_points = [
    { id: "pain-1", summary: "掉落資料不完整", evidence_count: 1, by_source: { 搜尋: 1 }, quotes, unsupported: false, rationale: "AI 推測：所以不知道該選哪個" },
    { id: "pain-2", summary: "不知道哪個最賺", evidence_count: 0, by_source: {}, quotes: [], unsupported: true, rationale: "這是需求摘要裡列的痛點，這次沒有找到佐證" },
  ];
  server.use(http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, context: { ...cp.context, pain_points } }])));
  renderApp("/projects/real-select_pain/discovery/pains");
  expect(await screen.findByText("AI 推測：所以不知道該選哪個")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: /不知道哪個最賺/ }));
  expect(screen.getByText("這是需求摘要裡列的痛點，這次沒有找到佐證")).toBeInTheDocument();
  expect(screen.queryByText(/只是 AI 的推測/)).not.toBeInTheDocument();
});
