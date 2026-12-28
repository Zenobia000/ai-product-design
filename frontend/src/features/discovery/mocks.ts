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

const gate = (id: string, kind: string, question: string, options: object[]) => ({ id, stage: "research", kind, seq: 2, question, options, multi_select: true, allow_text: false, status: "pending", created_at: AT });
const shot = (color: string, name: string) => `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="180" height="320"><rect width="180" height="320" fill="#fff"/><rect width="180" height="48" fill="${color}"/><text x="12" y="30" fill="#fff" font-size="16">${name}</text><rect x="12" y="68" width="156" height="60" rx="8" fill="#eee"/><rect x="12" y="260" width="156" height="36" rx="18" fill="${color}"/></svg>`)}`;
const gates: Record<string, ReturnType<typeof gate>> = {
  "demo-debate": gate("cp-debate", "debate_decide", "要先服務誰？有哪些假設要排進驗證？", [
    { id: "focus-p1", label: "先服務「小安」", description: "剛出社會", preview: { group: "focus" } },
    { id: "hyp-1", label: "記帳步驟少一半就會持續記", description: "適合問卷", preview: { group: "hypothesis" } },
    { id: "skip", label: "略過驗證", preview: { group: "skip" } },
  ]),
  "demo-gap": gate("cp-gap", "expert_decide", "資料還有缺口：要怎麼補？", [{ id: "export", label: "下載問卷" }, { id: "interview", label: "訪談" }, { id: "skip", label: "略過" }]),
  "demo-evidence": gate("cp-evidence", "evidence", "有真人資料嗎？", [{ id: "adopt", label: "採納" }, { id: "skip", label: "略過" }]),
};
gates["demo-concept"] = gate("cp-mvp", "select_mvp", "請勾選第一版功能", [{ id: "m1", label: "拍照記帳", description: "拍收據自動填金額", recommended: true }, { id: "m2", label: "每週摘要" }]);
gates["demo-evidence-raw"] = { ...gates["demo-evidence"]!, id: "cp-evidence-raw" };
gates["demo-heard"] = { ...gates["demo-concept"]!, id: "cp-heard" };
gates["demo-asked"] = gate("cp-asked", "select_mvp", "請勾選第一版功能", [{ id: "m1", label: "拍照記帳", recommended: true }, { id: "mvp-new-1", label: "「匯出報表」", recommended: true }]);
gates["demo-style"] = gate("cp-style", "select_style", "請選定介面風格", [{ id: "a", label: "清爽", preview: { bg: "#ffffff", primary: "#2f6f5e", ink: "#111111" } }, { id: "b", label: "溫暖", preview: { bg: "#fff8f0", primary: "#a0581f", ink: "#221100" } }, { id: "c", label: "沉穩", preview: { bg: "#f4f6fa", primary: "#2a3f6f", ink: "#10141f" } }]);
gates["demo-style"] = { ...gates["demo-style"]!, context: { style_previews: Object.fromEntries([["a", "#2f6f5e"], ["b", "#a0581f"], ["c", "#2a3f6f"]].map(([id, color]) => [id, { screens: ["首頁", "新增", "摘要"].map((name) => ({ name, image_url: shot(color!, name) })), metrics: { body_px: 16, contrast: 7.1 } }])) } } as ReturnType<typeof gate>;
gates["demo-prototype"] = gate("cp-trial", "trial", "請試用原型", [{ id: "accept", label: "交付" }, { id: "revise", label: "修改" }]);
gates["demo-prototype"] = { ...gates["demo-prototype"]!, context: { trial_notes: { simulated: [{ id: "sim-1", name: "收據辨識", detail: "固定回傳示意結果" }], not_implemented: [], unmet_criteria: [
  { id: "AC-1", status: "fail", description: "搜尋後只顯示符合的項目", reason: "" },
  { id: "AC-2", status: "unknown", description: "送出後出現成功提示", reason: "" },
] } } } as ReturnType<typeof gate>;
gates["demo-lost-trial"] = { ...gates["demo-prototype"]!, context: { trial_notes: { audit_note: "功能巡檢沒有完成：這一版還沒有逐一操作過每個按鈕，送測前請自己多點幾個地方。", lost_fixes: [{ version: 2, text: "存檔後沒有任何提示" }] } } } as ReturnType<typeof gate>;
for (const [id, cp] of Object.entries(gates)) {
  snapshots[id] = { ...base, id, title: "範例專案戊", idea: "做一個記帳工具", status: "waiting", stage: id === "demo-style" ? "design" : cp.kind === "trial" ? "develop" : "research", status_label: "等你決定", stages: stages(id === "demo-style" ? 2 : cp.kind === "trial" ? 3 : 1), waiting_for: { type: "checkpoint", checkpoint_id: cp.id }, pending_checkpoint: cp, pending_action: { type: "decide", kind: cp.kind, label: "等你決定", short: "前往", question: cp.question, checkpoint_id: cp.id } };
}

const persona = (id: string, name: string) => ({ id, name, role: "上班族", age: 28, background: "", grounded_in: [{ pain_index: 0, quote: "太麻煩", url: null }] });
const artifacts: Record<string, object> = {
  persona_debate: {
    disclaimer: "以下是 AI 模擬", personas: [persona("p1", "小安"), persona("p2", "阿哲")],
    questions: [{ id: "q1", text: "要不要自動分類？", pro_label: "要，省時間", con_label: "不要，想自己掌握", pro_turns: 1, con_turns: 1, common_ground: ["都不想打很多欄位"], stance_before: { p1: 0, p2: -50 }, stance_after: { p1: 60, p2: -50 },
      turns: [{ round: 1, persona_id: "p1", stance: "pro", text: "自動分好我才會繼續用" }, { round: 1, persona_id: "p2", stance: "con", text: "分錯了更麻煩" }] }],
    hypotheses: [{ id: "h1", text: "記帳步驟少一半就會持續記", from_persona_id: "p1", question_id: "q1", needs: "questionnaire", status: "open" }],
  },
  gap_questionnaire: {
    matrix: { features: ["自動分類"], competitors: ["示範二手書店", "臉書二手書交流社團", "蝦皮購物", "校園二手書市集", "示範課本租借平台"], cells: [["partial", "has", "none", "unknown", "has"]], ours: ["to_verify"] },
    competitor_meta: [{ name: "示範二手書店", url: "https://example.com/a", ai_inferred: false }, { name: "蝦皮購物", url: null, ai_inferred: true }],
    opportunities: [{ id: "o1", text: "拍照就記好", pain_index: 0, to_verify: "辨識夠不夠準", evidence_count: 2 }],
    gaps: [{ id: "g1", question: "願意拍照嗎？", kind: "info_gap", reason: "", hypothesis_id: "h1" }],
    questions: [{ id: "s1", gap_id: "g1", text: "你願意每次結帳拍一張嗎？", helps_with: "判斷要不要做拍照記帳" }],
    delivery: { mode: "export", note: "平台不寄信" },
  },
};

const evidenceReport = {
  empty: false, counts: { files: 1, respondents: 1, verified: 0, pending: 2 },
  files: [{ id: "f1", name: "訪談1.txt", kind: "transcript", size: 120, uploaded_at: AT, consent: { scope: "專案內部", reviewer: null } }],
  testimonies: [{ id: "t1", quote: "我通常隔天就忘了花多少", file_id: "f1", locator: { line_start: 3, line_end: 3 }, respondent_label: "受訪者 A", extracted_by: "ai", review_status: "pending", hypothesis_ids: ["h1"], stance: "support" },
    { id: "t2", quote: "我其實用試算表就夠了，不太想再裝一個", file_id: "f1", locator: { line_start: 7, line_end: 7 }, respondent_label: "受訪者 A", extracted_by: "ai", review_status: "pending", hypothesis_ids: [], stance: "refute" },
    { id: "t3", quote: "你們的表單可以再短一點", file_id: "f1", locator: { line_start: 9, line_end: 9 }, respondent_label: "受訪者 A", extracted_by: "ai", review_status: "rejected", hypothesis_ids: [], stance: "reserved" }],
  findings: [{ id: "n1", statement: "當下沒記就會忘記", stance: "support", testimony_ids: ["t1"], respondent_count: 1, status: "pending_review" }],
};

const concept = {
  version: 1, five_w1h: [],
  sections: [{ id: "one_liner", title: "一句話", status: "ready", items: [{ label: "產品", text: "拍照就記好帳", source: "research", evidence_count: 2 }] }],
  unverified: [{ text: "付費意願是 AI 先假設的", reason: "ai_guess" }],
};
/** demo-evidence：有結論、沒歸到結論、已退回各一則；demo-evidence-raw：完全沒有結論。核可與退回會記住，重新整理就還原。 */
const evidenceStore = new Map<string, typeof evidenceReport>();
const evidenceOf = (pid: string) => {
  if (!evidenceStore.has(pid)) evidenceStore.set(pid, { ...structuredClone(evidenceReport), ...(pid === "demo-evidence-raw" && { findings: [] }) });
  return evidenceStore.get(pid)!;
};
/** 受訪者怎麼說假設：只有支持、只有反駁、說法不一、還沒有說法各一條（demo-heard）；沒有假設看 demo-concept。 */
const said = (id: string, respondent_label: string, stance: string, quote: string) => ({ id, respondent_label, stance, quote });
const heardConcept = {
  ...concept, stats: { items: 8, research: 3, human_verified: 1, hypotheses: 4 },
  sections: [...concept.sections, { id: "hypotheses", title: "要驗證的假設", status: "partial", items: [
    { label: "假設 1", text: "當下沒記，之後就會忘記", source: "human_verified", evidence_count: 2, testimonies: [said("T1", "A01", "support", "我通常晚上才想到要記，可是早餐買了什麼、中午跟同事分攤了多少錢，那時候已經完全想不起來了，最後就乾脆整天都不記。"), said("T2", "B02", "support", "結帳的時候不記就沒了")] },
    { label: "假設 2", text: "願意每天花三分鐘記帳", source: "ai_simulated", testimonies: [said("T3", "A01", "refute", "三分鐘太久了，我不會每天做")] },
    { label: "假設 3", text: "看到分類圖表就會調整花費", source: "ai_simulated", testimonies: [said("T4", "A01", "support", "看到飲料花那麼多會少買"), said("T5", "B02", "refute", "看了也不會改")] },
    { label: "假設 4", text: "願意讓家人看到帳目", source: "ai_simulated" },
  ] }],
  unverified: [...concept.unverified, { text: "假設「願意每天花三分鐘記帳」：1 位受訪者反駁，還沒有人支持", reason: "no_human_evidence" }, { text: "假設「看到分類圖表就會調整花費」：1 位受訪者支持、1 位反駁，說法不一", reason: "no_human_evidence" }, { text: "有 2 則已核可的證言，沒有對應到任何假設", reason: "no_human_evidence" }],
};
const poc = { version: 1, preview_url: "/demo-prototype.html", features_implemented: ["拍照記帳"], known_limitations: ["辨識只是示意"] };

export const discoveryHandlers = [
  http.get("/api/projects/:pid/concept", ({ params }) => HttpResponse.json(params.pid === "demo-heard" ? heardConcept : concept)),
  http.get("/api/projects/:pid/poc/controls", () => HttpResponse.json({ available: true, controls: [{ page: "首頁", label: "新增支出" }, { page: "首頁", label: "新增支出" }] })),
  http.get("/api/projects/:pid/artifacts/:type", ({ params }) => HttpResponse.json(params.type !== "poc_build" ? (artifacts[params.type as string] ?? {})
      : params.pid === "demo-lost-trial" ? { ...poc, version: 3 } : poc)),
  http.get("/api/projects/:pid/real-evidence", ({ params }) => HttpResponse.json(evidenceOf(String(params.pid)))),
  http.post("/api/projects/:pid/real-evidence/testimonies/:tid/review", async ({ params, request }) => {
    const { review_status } = (await request.json()) as { review_status: string };
    const r = evidenceOf(String(params.pid));
    r.testimonies.filter((x) => x.id === params.tid).forEach((x) => { x.review_status = review_status; });
    // 和後端一樣：退回就從結論拿掉，再核可不會放回去
    if (review_status === "rejected") r.findings.forEach((f) => { f.testimony_ids = f.testimony_ids.filter((x) => x !== params.tid); });
    r.counts = { ...r.counts, verified: r.testimonies.filter((x) => x.review_status === "verified").length, pending: r.testimonies.filter((x) => x.review_status === "pending").length };
    return HttpResponse.json(r);
  }),
  http.get("/api/projects/:pid/interview", () => HttpResponse.json({ title: "訪談", hypotheses: [], questions: [{ id: "s1", text: "你通常什麼時候記帳？" }], consent_suggestions: ["專案內部"], sessions: [] })),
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
  http.get("/api/projects/:pid/checkpoints", ({ params }) => HttpResponse.json(params.pid === "demo-pains" ? [painGate] : gates[params.pid as string] ? [gates[params.pid as string]] : [])),
  http.get("/api/projects/:pid/artifacts", ({ params }) =>
    HttpResponse.json(params.pid === "demo-debate" ? [{ type: "persona_debate", version: 1, created_at: AT }] : params.pid === "demo-gap" ? [{ type: "gap_questionnaire", version: 1, created_at: AT }] : params.pid === "demo-prototype" ? [{ type: "poc_build", version: 1, created_at: AT }] : params.pid === "demo-lost-trial" ? [{ type: "poc_build", version: 3, created_at: AT }] : [])),
  http.get("/api/projects/:pid/tasks", () => HttpResponse.json([])),
  http.post("/api/projects/:pid/messages", () => HttpResponse.json({}, { status: 202 })),
  http.post("/api/projects/:pid/checkpoints/:cid/decision", () => HttpResponse.json({}, { status: 202 })),
];
