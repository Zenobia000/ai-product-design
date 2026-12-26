import { screen, within } from "@testing-library/react";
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
  // 推測放在引用下面，開頭的「AI 推測：」不重複
  const detail = within(await screen.findByRole("region", { name: "原文引用" }));
  const guess = detail.getByText(/所以不知道該選哪個/);
  expect(guess).toHaveTextContent(/^AI 推測 所以不知道該選哪個$/);
  expect(detail.getByText("「上面沒有提到」").compareDocumentPosition(guess) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  await userEvent.click(screen.getByRole("button", { name: /不知道哪個最賺/ }));
  expect(screen.getByText("這是需求摘要裡列的痛點，這次沒有找到佐證")).toBeInTheDocument();
  expect(screen.queryByText(/只是 AI 的推測/)).not.toBeInTheDocument();
});

it("P05 清單和決定卡分得出需求裡列的、AI 推測的與舊資料；標題只算有引用的痛點", async () => {
  const cp = real.gates.select_pain.checkpoints.find((c) => c.kind === "select_pain")!;
  const none = { evidence_count: 0, by_source: {}, quotes: [], unsupported: true };
  const quotes = [1, 2, 3].map((n) => ({ quote: `引文${n}`, url: `https://example.com/${n}`, source_type: "搜尋" }));
  const pain_points = [
    { id: "pain-1", summary: "甲", evidence_count: 2, by_source: { 搜尋: 2 }, quotes: quotes.slice(0, 2), unsupported: false },
    { id: "pain-2", summary: "乙", evidence_count: 1, by_source: { 搜尋: 1 }, quotes: quotes.slice(2), unsupported: false },
    { ...none, id: "pain-3", summary: "丙", rationale: "這是需求摘要裡列的痛點，這次沒有找到佐證" },
    { ...none, id: "pain-4", summary: "丁", rationale: "AI 推測：可能會忘記" },
    { ...none, id: "pain-5", summary: "戊" },
  ];
  const options = pain_points.map((p) => ({ id: p.id, label: p.summary }));
  server.use(http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, options, context: { ...cp.context, pain_points } }])));
  renderApp("/projects/real-select_pain/discovery/pains");
  expect(await screen.findByText("3 則引用整理成 2 個痛點，另有 3 個沒有找到佐證")).toBeInTheDocument();
  const list = within(screen.getByRole("list", { name: "痛點群" }));
  for (const [summary, label] of [["丙", "需求裡列的・沒有找到佐證"], ["丁", "AI 推測・沒有找到佐證"], ["戊", "沒有找到佐證"]] as const) {
    expect(within(list.getByRole("button", { name: new RegExp(summary) })).getByText(label)).toBeInTheDocument();
    expect(screen.getByRole("checkbox", { name: new RegExp(summary) })).toHaveAccessibleName(`${summary} ${label}`);   // 決定卡的說明在同一個 label 裡
  }
});

const showQuoted = async (urls: string[][]) => {
  const cp = real.gates.select_pain.checkpoints.find((c) => c.kind === "select_pain")!;
  const pain_points = urls.map((list, i) => ({
    id: `pain-${i + 1}`, summary: `痛點${i + 1}`, evidence_count: list.length, by_source: { 搜尋: list.length }, unsupported: false,
    quotes: list.map((url, n) => ({ quote: `引文${i}-${n}`, url, source_type: "搜尋" })),
  }));
  server.use(http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ ...cp, context: { ...cp.context, pain_points } }])));
  renderApp("/projects/real-select_pain/discovery/pains");
  await screen.findByRole("list", { name: "痛點群" });
};

it("P05 不同痛點引到同一串討論時在總數那行提醒；只有一個來源網站也列出", async () => {
  await showQuoted([["https://forum.example.com/t/1#a", "https://forum.example.com/t/1#b"], ["https://forum.example.com/t/1"], ["https://forum.example.com/t/2"]]);
  expect(screen.getByText("4 則引用整理成 3 個痛點，引用中有 3 則來自同一串討論。")).toBeInTheDocument();
  expect(within(screen.getByRole("list", { name: "引用來源" })).getByText("forum.example.com 4 則")).toBeInTheDocument();
});

it("P05 同一串討論只出現在一個痛點裡不提醒", async () => {
  await showQuoted([["https://forum.example.com/t/1#a", "https://forum.example.com/t/1#b"], ["https://forum.example.com/t/2"]]);
  expect(screen.getByText("3 則引用整理成 2 個痛點")).toBeInTheDocument();
});

it("P05 多串時加總，沒有佐證的另起一句", async () => {
  await showQuoted([["https://forum.example.com/t/1", "https://forum.example.com/t/2"], ["https://forum.example.com/t/1", "https://forum.example.com/t/2", "https://forum.example.com/t/2#c"], []]);
  expect(screen.getByText("5 則引用整理成 2 個痛點，引用中有 5 則集中在 2 串討論。另有 1 個痛點沒有找到佐證。")).toBeInTheDocument();
});
