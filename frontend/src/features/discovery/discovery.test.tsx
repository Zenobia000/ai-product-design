import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";

describe("P04 反問", () => {
  it("一次一題，略過的題送 __skip__，複選送陣列", async () => {
    let body: unknown;
    server.use(http.post("/api/projects/:pid/messages", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({}, { status: 202 });
    }));
    renderApp("/projects/demo-discovery/discovery/intake");
    await userEvent.click(await screen.findByRole("button", { name: "略過" }));
    await userEvent.click(screen.getByRole("checkbox", { name: "看不懂花費" }));
    await userEvent.click(screen.getByRole("button", { name: "送出" }));
    await waitFor(() => expect(body).toEqual({ content: "最想先解決什麼？：看不懂花費", answers: { q1: "__skip__", q2: ["看不懂花費"] } }));
  });
});

describe("P05 痛點", () => {
  it("預設不勾，沒勾不能送出，勾了送出選項", async () => {
    let body: unknown;
    server.use(http.post("/api/projects/:pid/checkpoints/:cid/decision", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({}, { status: 202 });
    }));
    renderApp("/projects/demo-pains/discovery/pains");
    const submit = await screen.findByRole("button", { name: "採納痛點" });
    expect(submit).toBeDisabled();
    await userEvent.click(screen.getByRole("checkbox", { name: /^記錄太花時間/ }));
    await userEvent.click(screen.getByRole("button", { name: "採納 1 個痛點" }));
    await waitFor(() => expect(body).toEqual({ option_ids: ["pain-1"] }));
  });
});

describe("P06 辯論", () => {
  it("開啟報告後只有一張決定卡，勾的內容關掉後還在", async () => {
    renderApp("/projects/demo-debate/discovery/debate");
    await userEvent.click(await screen.findByRole("checkbox", { name: /記帳步驟少一半/ }));
    await userEvent.click(screen.getByRole("button", { name: "開啟報告" }));
    expect(screen.getAllByRole("button", { name: "用問卷驗證假設" })).toHaveLength(1);
    await userEvent.click(screen.getByRole("button", { name: "關閉" }));
    expect(screen.getByRole("checkbox", { name: /記帳步驟少一半/ })).toBeChecked();
  });
});

describe("P08 真人證據", () => {
  it("沒有已核可的證言時不能採納，並寫出原因", async () => {
    renderApp("/projects/demo-evidence/discovery/evidence");
    const adopt = await screen.findByRole("button", { name: "採納結論" });
    expect(adopt).toBeDisabled();
    expect(adopt).toHaveAccessibleDescription("還沒有已核可的證言，不能採納");
  });
  it("沒有歸到結論的證言列在最後，一樣可以核可", async () => {
    let sent: unknown;
    server.use(http.post("/api/projects/:pid/real-evidence/testimonies/:tid/review", async ({ params, request }) => { sent = [params.tid, await request.json()]; return HttpResponse.json({}); }));
    renderApp("/projects/demo-evidence/discovery/evidence?view=report");
    const loose = await screen.findByRole("region", { name: "沒有歸到結論的證言" });
    expect(within(loose).getByRole("heading")).toHaveTextContent("沒有歸到結論的證言（1 則）");
    expect(loose).toHaveTextContent("請逐則核可或退回。還有 1 則待你複核。");
    expect(loose).toHaveTextContent("反駁");
    expect(loose).not.toHaveTextContent("我通常隔天就忘了花多少");
    await userEvent.click(within(loose).getByRole("button", { name: "核可" }));
    await waitFor(() => expect(sent).toEqual(["t2", { review_status: "verified" }]));
  });
  const evidence = (rows: [string, string][], ids?: string[]) => http.get("/api/projects/:pid/real-evidence", () => HttpResponse.json({
    files: [], counts: { files: 1, respondents: 0, verified: 0, pending: 0 }, empty: false,
    testimonies: rows.map(([id, review_status]) => ({ id, quote: `原話 ${id}`, file_id: "f1", locator: { line_start: 1, line_end: 1 }, respondent_label: "A", extracted_by: "ai", review_status, hypothesis_ids: [] })),
    findings: ids ? [{ id: "n1", statement: "嫌麻煩", stance: "support", testimony_ids: ids, respondent_count: 0, status: "unverified" }] : [],
  }));
  const report = "/projects/demo-evidence/discovery/evidence?view=report";
  it("都歸到結論就不出現", async () => {
    server.use(evidence([["t1", "pending"]], ["t1"]));
    renderApp(report);
    expect(await screen.findByText("「原話 t1」")).toBeInTheDocument();
    expect(screen.queryByText(/沒有歸到結論|已退回的證言|沒有整理出結論/)).not.toBeInTheDocument();
  });
  it("一條結論都沒有時，說明只寫一次；都核可了就不再催", async () => {
    server.use(evidence([["t1", "verified"]]));
    renderApp(report);
    const loose = await screen.findByRole("region", { name: "沒有歸到結論的證言" });
    expect(loose).toHaveTextContent("AI 沒有整理出結論。「原話 t1」");
    expect(screen.queryByText("還沒有整理出結論。")).not.toBeInTheDocument();
  });
  it("退回後移到最後一段，原本那段說明去了哪裡並接住焦點；再核可放到沒有歸到結論", async () => {
    let state = evidence([["t1", "pending"], ["t2", "pending"]], ["t1", "t2"]);
    server.use(
      http.get("/api/projects/:pid/real-evidence", (info) => state.run({ request: info.request, requestId: info.requestId }).then((x) => x?.response)),
      http.post("/api/projects/:pid/real-evidence/testimonies/:tid/review", async ({ request }) => {
        const { review_status } = (await request.json()) as { review_status: string };
        state = evidence([["t1", review_status], ["t2", "pending"]], ["t2"]);
        return HttpResponse.json({});
      }),
    );
    renderApp(report);
    const finding = await screen.findByRole("region", { name: "嫌麻煩" });
    await userEvent.click(within(finding).getAllByRole("button", { name: "退回" })[0]!);
    const said = await within(finding).findByRole("status");
    expect(said).toHaveTextContent("已退回，移到最下面的「已退回的證言」。");
    expect(said.parentElement).toHaveFocus();
    const rejected = screen.getByRole("region", { name: "已退回的證言" });
    expect(rejected).toHaveTextContent("原話 t1");
    await userEvent.click(within(rejected).getByRole("button", { name: "核可" }));
    const back = await screen.findByText("已核可，放到「沒有歸到結論的證言」。");
    expect(back.closest("[tabindex]")).toHaveFocus();
    expect(screen.queryByRole("region", { name: "已退回的證言" })).not.toBeInTheDocument();
    expect(screen.getByRole("region", { name: "沒有歸到結論的證言" })).toHaveTextContent("原話 t1");
  });
  it("核可或退回失敗時說沒有收到結果", async () => {
    server.use(http.post("/api/projects/:pid/real-evidence/testimonies/:tid/review", () => HttpResponse.json({}, { status: 500 })));
    renderApp(report);
    await userEvent.click((await screen.findAllByRole("button", { name: "退回" }))[0]!);
    expect(await screen.findByText("沒有收到結果，請先重新讀取")).toBeInTheDocument();
  });
  /** 存檔與擷取的假後端：記下送了什麼；擷取前幾次失敗、之後讀不讀得到資料由參數決定。 */
  function store({ failStarts = 0, unreadable = false } = {}) {
    const sent: string[] = [];
    let status = "idle", saved = 0;
    const save = (what: string) => () => { sent.push(what); saved += 1; return HttpResponse.json({}); };
    server.use(
      http.get("/api/projects/:pid/real-evidence", () => {
        if (unreadable && saved) return HttpResponse.json({}, { status: 500 });
        return HttpResponse.json({
          files: Array.from({ length: saved }, (_, i) => ({ id: `f${i}`, name: `檔案${i}.txt`, kind: "transcript", size: 1, uploaded_at: "", extracted: false, consent: { scope: "x", reviewer: null } })),
          testimonies: [], findings: [], counts: { files: saved, respondents: 0, verified: 0, pending: 0 }, empty: !saved, extract_status: status,
        });
      }),
      http.post("/api/projects/:pid/interview/sessions", save("session")),
      http.post("/api/projects/:pid/real-evidence/files", save("file")),
      http.post("/api/projects/:pid/real-evidence/extract", () => {
        sent.push("extract");
        if (failStarts-- > 0) return HttpResponse.json({}, { status: 500 });
        status = "running";
        return HttpResponse.json({ status: "running" }, { status: 202 });
      }),
    );
    return { sent };
  }
  async function interview() {
    await userEvent.click(await screen.findByRole("button", { name: "記錄一場訪談" }));
    await userEvent.type(await screen.findByLabelText(/^受訪者代號（必填）/), "A01");
    await userEvent.type(screen.getByLabelText(/^同意範圍（必填）/), "專案內部");
    await userEvent.type(screen.getByLabelText(/你通常什麼時候記帳/), "晚上");
    await userEvent.click(screen.getByRole("button", { name: "儲存這場訪談" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
  }
  const page = "/projects/demo-evidence/discovery/evidence";
  it("訪談存檔後接著開始擷取", async () => {
    const { sent } = store();
    renderApp(page);
    await interview();
    expect(sent).toEqual(["session", "extract"]);
    expect(await screen.findByText("AI 正在擷取證言")).toBeInTheDocument();
    expect(screen.queryByText(/還沒擷取證言/)).not.toBeInTheDocument();
  });
  it("訪談存好但擷取沒開始：關掉表單、說明已存好，可以再開始，不重送訪談", async () => {
    const { sent } = store({ failStarts: 2 });
    renderApp(page);
    await interview();
    const notice = (await screen.findByText("有 1 份資料已存好，還沒擷取證言")).closest<HTMLElement>("[role=status]")!;
    expect(notice).toHaveTextContent("不用再上傳或填寫一次。");
    await userEvent.click(within(notice).getByRole("button", { name: "開始擷取" }));
    expect(await screen.findByText("沒有開始擷取，請再試一次。")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "開始擷取" }));
    expect(await screen.findByText("AI 正在擷取證言")).toBeInTheDocument();
    expect(sent).toEqual(["session", "extract", "extract", "extract"]);
  });
  it("上傳逐字稿存好但擷取沒開始，也一樣", async () => {
    const { sent } = store({ failStarts: 1 });
    renderApp(page);
    await userEvent.click(await screen.findByRole("button", { name: "上傳逐字稿" }));
    const file = Object.assign(new File(["受訪者：很麻煩"], "a.txt", { type: "text/plain" }), { text: async () => "受訪者：很麻煩" });      // jsdom 沒有 File.text
    await userEvent.upload(screen.getByLabelText(/^逐字稿檔/), file);
    await userEvent.type(screen.getByLabelText(/^同意範圍（必填）/), "專案內部");
    await userEvent.click(screen.getByRole("button", { name: "上傳" }));
    expect(await screen.findByText("有 1 份資料已存好，還沒擷取證言")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(sent).toEqual(["file", "extract"]);
  });
  it("存好之後連資料都讀不到，仍說已存好", async () => {
    store({ failStarts: 1, unreadable: true });
    renderApp(page);
    await interview();
    expect(await screen.findByText("資料已存好，還沒擷取證言，現在也讀不到最新內容", {}, { timeout: 8000 })).toBeInTheDocument();
    // 存檔前的舊數字和舊標題不能留著，會和「已存好」矛盾
    expect(screen.queryByRole("button", { name: "開啟報告" })).not.toBeInTheDocument();
    expect(screen.queryByText("讀不到真人資料")).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "現在讀不到訪談資料，要先往下嗎？" })).toBeInTheDocument();
  }, 15000);

  const file = (id: string, extracted: boolean) => ({ id, name: `${id}.txt`, kind: "transcript", size: 1, uploaded_at: "", consent: { scope: "專案內部", reviewer: null }, extracted });
  const said = { id: "T1", quote: "很麻煩", file_id: "a", locator: { line_start: 1, line_end: 1 }, respondent_label: "A01", extracted_by: "ai", review_status: "verified", hypothesis_ids: [] };
  const show = (over: object) => {
    server.use(http.get("/api/projects/:pid/real-evidence", () => HttpResponse.json({ files: [], testimonies: [], findings: [], counts: { files: 1, respondents: 1, verified: 0, pending: 0 }, empty: false, extract_status: "idle", ...over })));
    renderApp(page);
  };
  it.each([
    ["沒有訪談資料，要先往下嗎？", { empty: true }],
    ["訪談資料還沒擷取完，要先往下嗎？", { files: [file("a", false)] }],
    ["還在擷取證言，要先往下嗎？", { files: [file("a", false)], extract_status: "running" }],
    ["訪談資料裡沒有找到證言，要先往下嗎？", { files: [file("a", true)] }],
  ])("決定卡的標題照資料的狀態：%s", async (title, over) => {
    show(over);
    expect(await screen.findByRole("heading", { name: title })).toBeInTheDocument();
  });
  it("一份成功、一份失敗：不說成全部失敗，採納前提醒沒擷取的那份", async () => {
    show({ files: [file("a", true), file("b", false)], testimonies: [said], counts: { files: 2, respondents: 1, verified: 1, pending: 0 }, extract_status: "error", extract_error: "「b.txt」沒有擷取完" });
    expect(await screen.findByText("有 1 份資料沒有擷取完")).toBeInTheDocument();
    expect(screen.getByText("其他資料的證言都還在。")).toBeInTheDocument();
    expect(screen.getByText("還有 1 份資料沒擷取，現在採納不會包含它們。")).toBeInTheDocument();
    expect(within(screen.getByRole("region", { name: "已上傳檔案" })).getAllByText("還沒擷取")).toHaveLength(1);
  });
});

describe("P09 概念書", () => {
  it("功能預設不勾，勾了之後要再次確認", async () => {
    renderApp("/projects/demo-concept/discovery/concept");
    const go = await screen.findByRole("button", { name: "開始設計介面" });
    expect(go).toBeDisabled();
    await userEvent.click(screen.getByRole("checkbox", { name: /拍照記帳/ }));
    await userEvent.click(go);
    expect(await screen.findByRole("dialog", { name: "採用這份概念書？" })).toHaveTextContent("尚未用真人驗證");
  });
});

describe("P11 原型", () => {
  it("送去測試只換頁，不回覆 trial 關卡", async () => {
    let decided = false;
    server.use(http.post("/api/projects/:pid/checkpoints/:cid/decision", () => { decided = true; return HttpResponse.json({}); }));
    const { router } = renderApp("/projects/demo-prototype/discovery/prototype");
    await userEvent.click(await screen.findByRole("button", { name: "送去測試" }));
    expect(router.state.location.pathname).toBe("/projects/demo-prototype/testing/personas");
    expect(decided).toBe(false);
  });
});

describe("0→1 失敗與過期", () => {
  const snapshot = (extra: object) => http.get("/api/projects/:pid", () => HttpResponse.json({
    id: "demo-pains", title: "丁", idea: "記帳", mode: "0to1", phase: "discovery", status: "waiting", stage: "research", updated_at: "2026-12-25T00:00:00Z",
    stages: [{ key: "research", label: "研究", status: "waiting" }], ...extra,
  }));
  it("失敗時顯示原因與再試一次，不顯示空狀態", async () => {
    let retried = false;
    server.use(
      snapshot({ status: "failed", error: "boom", failure: { kind: "timeout", retryable: true, message: "x" } }),
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([])),
      http.post("/api/projects/:pid/retry", () => { retried = true; return HttpResponse.json({}, { status: 202 }); }),
    );
    renderApp("/projects/demo-pains/discovery/pains");
    expect(await screen.findByText("等太久沒有回應")).toBeInTheDocument();
    expect(screen.queryByText("找不到相關的公開貼文")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "再試一次" }));
    await waitFor(() => expect(retried).toBe(true));
  });
  it("失敗時指回最近一個做過決定的步驟", async () => {
    server.use(
      snapshot({ status: "failed", error: "boom", failure: { kind: "exception", retryable: true, message: "x" } }),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([
        { id: "c1", kind: "confirm_brief", status: "decided", options: [] },
        { id: "c2", kind: "debate_decide", status: "decided", options: [] },
        { id: "c3", kind: "select_mvp", status: "decided", superseded: true, options: [] },
      ])),
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([])),
    );
    renderApp("/projects/demo-pains/discovery/pains");
    expect(await screen.findByRole("link", { name: "回上一步：人設辯論" })).toHaveAttribute("href", "/projects/demo-pains/discovery/debate");
    expect(screen.getByText(/回「人設辯論」按「重做這一步」/)).toBeInTheDocument();
  });
  it.each([
    ["auth", "設定好了，再試一次", true],
    ["billing", "設定好了，再試一次", false],
    ["quota", "再試一次", false],
  ])("要改設定的失敗（%s）保留重試，不指去重做", async (kind, label, restart) => {
    let retried = false;
    server.use(
      snapshot({ status: "failed", error: "boom", failure: { kind, retryable: false, message: "x" } }),
      http.get("/api/projects/:pid/checkpoints", () => HttpResponse.json([{ id: "c2", kind: "debate_decide", status: "decided", options: [] }])),
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([])),
      http.post("/api/projects/:pid/retry", () => { retried = true; return HttpResponse.json({}, { status: 202 }); }),
    );
    renderApp("/projects/demo-pains/discovery/pains");
    await userEvent.click(await screen.findByRole("button", { name: label }));
    await waitFor(() => expect(retried).toBe(true));
    expect(screen.queryByText("改好設定後要先重新啟動系統，再按「設定好了，再試一次」。") !== null).toBe(restart);
    expect(screen.queryByRole("link", { name: /回上一步/ })).not.toBeInTheDocument();
    expect(screen.queryByText(/重做這一步/)).not.toBeInTheDocument();
  });
  it("別頁的文件過期不在這一頁顯示", async () => {
    server.use(snapshot({ stale_artifacts: ["poc_build"] }));
    renderApp("/projects/demo-pains/discovery/pains");
    await screen.findByRole("heading", { level: 1, name: "痛點收集" });
    await screen.findByText("做一個記帳工具");
    expect(screen.queryByText("這份結果依舊版產生")).not.toBeInTheDocument();
  });
});

describe("P09 選擇保留", () => {
  it("開啟報告再關掉，勾選與備註都還在", async () => {
    renderApp("/projects/demo-concept/discovery/concept");
    await userEvent.click(await screen.findByRole("checkbox", { name: /拍照記帳/ }));
    await userEvent.type(screen.getByRole("textbox", { name: /^給下一步的補充/ }), "要能離線");
    await userEvent.click(screen.getByRole("button", { name: "開啟報告" }));
    expect(screen.getByRole("checkbox", { name: /拍照記帳/ })).toBeChecked();
    await userEvent.click(screen.getByRole("button", { name: "關閉" }));
    expect(screen.getByRole("checkbox", { name: /拍照記帳/ })).toBeChecked();
    expect(screen.getByRole("textbox", { name: /^給下一步的補充/ })).toHaveValue("要能離線");
  });
});

describe("進行中", () => {
  it("原型建置中不說「原型還沒做好」", async () => {
    server.use(
      http.get("/api/projects/:pid", () => HttpResponse.json({ id: "demo-pains", title: "丁", idea: "記帳", mode: "0to1", phase: "discovery", status: "running", stage: "develop", updated_at: "2026-12-25T00:00:00Z", stages: [{ key: "develop", label: "開發", status: "running" }] })),
      http.get("/api/projects/:pid/artifacts", () => HttpResponse.json([])),
    );
    renderApp("/projects/demo-pains/discovery/prototype");
    expect(await screen.findByText("正在開發，完成後會出現在這裡。")).toBeInTheDocument();
    expect(screen.queryByText("原型還沒做好")).not.toBeInTheDocument();
  });
});

describe("下一步指引", () => {
  it("待決定的事在別頁時給連結，在本頁時不給", async () => {
    renderApp("/projects/demo-pains/discovery/intake");
    expect(await screen.findByRole("link", { name: "前往：選痛點" })).toHaveAttribute("href", "/projects/demo-pains/discovery/pains");
  });
});

describe("P11 驗收摘要", () => {
  it("分開沒過與無法判定，預設收合", async () => {
    renderApp("/projects/demo-prototype/discovery/prototype");
    const summary = await screen.findByText("驗收：1 條沒過、1 條無法判定（仍可送去測試）");
    expect(summary.closest("details")).not.toHaveAttribute("open");
  });
});

describe("結案後停用", () => {
  const closed = http.get("/api/projects/:pid", () => HttpResponse.json({
    id: "demo-evidence", title: "戊", idea: "記帳", mode: "0to1", phase: "closed", status: "delivered", stage: "verify", updated_at: "2026-12-25T00:00:00Z",
    stages: [{ key: "research", label: "研究", status: "done" }],
  }));
  it("P08 不顯示任何寫入動作，改放結案提示", async () => {
    server.use(closed);
    renderApp("/projects/demo-evidence/discovery/evidence");
    expect(await screen.findByText("專案已結案，重新打開後才能修改")).toBeInTheDocument();
    await screen.findByText("訪談1.txt");
    for (const name of ["上傳逐字稿", "記錄一場訪談", "刪除 訪談1.txt", "傳送訊息", "重做這一步", "略過", "採納結論"])
      expect(screen.queryByRole("button", { name })).not.toBeInTheDocument();
  });
});

describe("P11 限制說明", () => {
  it("用 trial_notes，不顯示 known_limitations", async () => {
    renderApp("/projects/demo-prototype/discovery/prototype");
    expect(await screen.findByText("收據辨識：固定回傳示意結果")).toBeInTheDocument();
    expect(screen.queryByText("辨識只是示意")).not.toBeInTheDocument();
    expect(screen.queryByText(/功能巡檢沒有完成/)).not.toBeInTheDocument();
  });

  it.each([["0to1", true], ["1to100", false]])("%s 專案的原型能不能下載檔案", async (mode, can) => {
    server.use(http.get("/api/projects/:pid", ({ params }) => HttpResponse.json({
      id: params.pid, title: "甲", idea: "記帳", mode, phase: "discovery", status: "waiting", stage: "verify", stages: [], status_label: "等你確認", updated_at: "2026-12-25T09:00:00Z" })),
      http.get("/api/projects/:pid/artifacts/poc_build", () => HttpResponse.json({
        version: 1, preview_url: "http://prj_a-v1.localhost:4173/preview/prj_a/v1/", features_implemented: [], known_limitations: [] })));
    renderApp("/projects/demo-prototype/discovery/prototype");
    await waitFor(() => expect(screen.getByTitle(/原型 v\d+ 預覽/)).toBeInTheDocument());
    const frame = screen.getByTitle(/原型 v\d+ 預覽/);
    expect(frame.getAttribute("sandbox")!.includes("allow-downloads")).toBe(can);
    expect(frame.getAttribute("allow")).toBe(can ? "clipboard-write" : null);
  });

  it("功能巡檢沒有完成時要明說", async () => {
    renderApp("/projects/demo-lost-trial/discovery/prototype");
    expect(await screen.findByText(/功能巡檢沒有完成：這一版還沒有逐一操作過每個按鈕/)).toBeInTheDocument();
  });
});

describe("手機寬度的順序", () => {
  it("決定卡在對話紀錄前面", async () => {
    vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
    try {
      renderApp("/projects/demo-pains/discovery/pains");
      const decide = await screen.findByRole("button", { name: /採納痛點/ });
      const chat = screen.getByRole("list", { name: "對話紀錄" });
      expect(decide.compareDocumentPosition(chat) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    } finally {
      vi.unstubAllGlobals();
    }
  });
});

describe("需求釐清被拒答", () => {
  it("可以帶著原文字另開專案", async () => {
    server.use(http.get("/api/projects/:pid", () => HttpResponse.json({
      id: "demo-pains", title: "丁", idea: "做一個記帳工具", mode: "0to1", phase: "discovery", status: "failed", stage: "clarify", updated_at: "2026-12-25T00:00:00Z",
      stages: [{ key: "clarify", label: "需求", status: "failed" }], error: "refused", failure: { kind: "refused", step: "pm_clarify", retryable: true, message: "x" },
    })));
    const { router } = renderApp("/projects/demo-pains/discovery/intake");
    await userEvent.click(await screen.findByRole("link", { name: "修改想法後另開專案" }));
    expect(router.state.location.pathname).toBe("/");
    expect(router.state.location.state).toEqual({ idea: "做一個記帳工具" });
  });
});

describe("P11 可以點的地方", () => {
  it("去重複、預設收合", async () => {
    renderApp("/projects/demo-prototype/discovery/prototype");
    const summary = await screen.findByText("可以點的地方（1 個）");
    expect(summary.closest("details")).not.toHaveAttribute("open");
    expect(screen.getAllByText("首頁：新增支出")).toHaveLength(1);
  });
});
