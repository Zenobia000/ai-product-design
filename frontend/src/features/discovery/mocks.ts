/** 0→1 既有端點的假資料：demo-discovery 停在反問、demo-pains 停在選痛點。 */
import { http, HttpResponse } from "msw";

const AT = "2026-12-25T02:00:00Z";
const stages = (current: number) =>
  (["clarify", "research", "design", "develop", "verify"] as const).map((key, i) => ({
    key, label: ["需求", "研究", "設計", "開發", "測試"][i], status: i < current ? "done" : i === current ? "waiting" : "pending",
  }));
const base = { mode: "0to1", phase: "discovery", round: 0, created_at: AT, updated_at: AT, stale_artifacts: [] };

export const painGate = {
  id: "cp-pain", stage: "research", kind: "select_pain", seq: 1, question: "用哪些痛點往下做產品？", multi_select: true, allow_text: true, status: "pending", created_at: AT,
  options: [{ id: "pain-1", label: "記錄太花時間" }, { id: "pain-2", label: "看不懂花在哪裡" }],
  context: {
    pain_points: [
      { id: "pain-1", summary: "記錄太花時間", evidence_count: 2, by_source: { 搜尋: 2 }, quotes: [{ quote: "每次都要打一堆欄位，三天就放棄了", url: "https://example.com/post/1", source_type: "搜尋" }] },
      { id: "pain-2", summary: "看不懂花在哪裡", evidence_count: 1, by_source: { AI推測: 1 }, quotes: [{ quote: "分類太多反而看不出重點", url: null, source_type: "AI推測" }] },
    ],
  },
};

const snapshots: Record<string, object> = {
  "demo-discovery": { ...base, id: "demo-discovery", title: "範例專案甲", idea: "做一個記帳工具", status: "waiting", stage: "clarify", status_label: "等你回答", stages: stages(0), waiting_for: { type: "message" }, pending_checkpoint: null, pending_action: { type: "answer", kind: "confirm_brief", label: "等你回答", short: "回答問題", question: "主要給誰用？", checkpoint_id: null } },
  "demo-pains": { ...base, id: "demo-pains", title: "範例專案丁", idea: "做一個記帳工具", status: "waiting", stage: "research", status_label: "等你決定", stages: stages(1), waiting_for: { type: "checkpoint", checkpoint_id: "cp-pain" }, pending_checkpoint: painGate, pending_action: { type: "decide", kind: "select_pain", label: "等你決定", short: "選痛點", question: "用哪些痛點往下做產品？", checkpoint_id: "cp-pain" } },
};

const questions = [
  { id: "q1", text: "主要給誰用？", options: ["剛出社會的人", "有家庭的人"], field: "target_users" },
  { id: "q2", text: "最想先解決什麼？", options: ["記錄太麻煩", "看不懂花費"], multi: true, field: "pain_points" },
];

export const discoveryHandlers = [
  http.get("/api/projects/:pid", ({ params }) => {
    const snapshot = snapshots[params.pid as string];
    return snapshot ? HttpResponse.json(snapshot) : undefined;
  }),
  http.get("/api/projects/:pid/messages", ({ params }) =>
    HttpResponse.json(params.pid === "demo-discovery"
      ? [
          { id: "m1", role: "user", content: "做一個記帳工具", created_at: AT },
          {
            id: "m2", role: "assistant", agent: "pm", content: "先問兩個問題。", created_at: AT,
            meta: { questions, draft: { missing: 1, rows: [
              { field: "pain_points", label: "想解決的問題", value: "做一個記帳工具", source: "user" },
              { field: "target_users", label: "目標客群", value: null, source: null },
              { field: "constraints", label: "限制與假設", value: "先做手機版", source: "ai_guess" },
            ] } },
          },
        ]
      : [{ id: "m1", role: "user", content: "做一個記帳工具", created_at: AT }])),
  http.get("/api/projects/:pid/checkpoints", ({ params }) => HttpResponse.json(params.pid === "demo-pains" ? [painGate] : [])),
  http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([])),
  http.get("/api/projects/:pid/tasks", () => HttpResponse.json([])),
  http.post("/api/projects/:pid/messages", () => HttpResponse.json({}, { status: 202 })),
  http.post("/api/projects/:pid/checkpoints/:cid/decision", () => HttpResponse.json({}, { status: 202 })),
];
