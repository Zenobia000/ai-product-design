import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { expect, it } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";
import real from "./fixtures/real.json";

const report = {
  ...real.artifacts.research_report,
  warnings: ["有一個來源讀不到", "痛點只找到很少的引用", "這次只找到 1 家競品", "沒有整理出差異化重點"],
  warning_kinds: { "痛點只找到很少的引用": "pains", "這次只找到 1 家競品": "competitors", "沒有整理出差異化重點": "differentiators" },
};
const serve = () => server.use(http.get("/api/projects/:pid/artifacts/research_report", () => HttpResponse.json(report)));

it("痛點頁只留和痛點有關的提醒，沒有分類的也留著", async () => {
  serve();
  renderApp("/projects/real-select_pain/discovery/pains");
  expect(await screen.findByText("痛點只找到很少的引用")).toBeInTheDocument();
  expect(screen.getByText("有一個來源讀不到")).toBeInTheDocument();
  expect(screen.queryByText("這次只找到 1 家競品")).not.toBeInTheDocument();
  expect(screen.queryByText("沒有整理出差異化重點")).not.toBeInTheDocument();
});

it("競品與差異化的提醒在競品那頁", async () => {
  serve();
  renderApp("/projects/real-expert_decide/discovery/gap");
  expect(await screen.findByText("這次只找到 1 家競品")).toBeInTheDocument();
  expect(screen.getByText("沒有整理出差異化重點")).toBeInTheDocument();
  expect(screen.queryByText("痛點只找到很少的引用")).not.toBeInTheDocument();
  expect(screen.queryByText("有一個來源讀不到")).not.toBeInTheDocument();
});

const atConcept = async (choice: string[]) => {
  serve();
  const gates = real.gates.select_mvp.checkpoints.filter((c) => c.kind !== "debate_decide");
  const debate = { ...gates[0], id: "cp-debate", kind: "debate_decide", status: "decided", superseded: false, user_decision: { option_ids: choice, text: "" } };
  server.use(http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([debate, ...gates])));
  renderApp("/projects/real-select_mvp/discovery/concept");
  await screen.findByRole("button", { name: "開啟報告" });
};

it("略過競品頁時，概念書上方放競品資料的提醒", async () => {
  await atConcept(["skip"]);
  expect(await screen.findByText("這次只找到 1 家競品")).toBeInTheDocument();
  expect(screen.getByText("沒有整理出差異化重點")).toBeInTheDocument();
  expect(screen.queryByText("痛點只找到很少的引用")).not.toBeInTheDocument();
});

it("走過競品頁的，概念書不重複顯示", async () => {
  await atConcept(["H1"]);
  expect(screen.queryByText("競品資料的提醒")).not.toBeInTheDocument();
  expect(screen.queryByText("這次只找到 1 家競品")).not.toBeInTheDocument();
});
