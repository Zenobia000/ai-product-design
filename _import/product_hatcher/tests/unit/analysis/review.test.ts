// 核對模型輸出：真實引用、等級計算、不得列為問題的任務。模型答案都是假的，不代表真實 Claude 的品質。
import { readFileSync } from "node:fs";
import { describe, expect, test } from "vitest";
import { replayProgress } from "../../../src/shared/derive.ts";
import { reviewDraft } from "../../../src/server/analysis/review.ts";

const ROOT = new URL("../../../", import.meta.url);
const json = (path: string) => JSON.parse(readFileSync(new URL(path, ROOT), "utf8"));
const full = json("contracts/examples/valid/run_full/run.json"), stopped = json("contracts/examples/valid/run_stopped/run.json"), revised = json("contracts/examples/valid/run_revised/run.json");

/** 契約範例中已確認正確的問題，轉成模型輸出的格式。 */
const { issueId: _, ...blocker } = full.analysis.issues[0], { issueId: __, ...minor } = full.analysis.issues[1];
const { observationId: ___, ...observation } = full.analysis.observations[0];
const review = (record: any, issues: any[], observations: any[] = []) => reviewDraft(structuredClone({ issues, observations }) as any, record);

describe("契約範例", () => {
  test("正確的輸出原樣通過", () => {
    const result = review(full, [blocker, minor], [observation]);
    expect(result).toEqual({ issues: full.analysis.issues, observations: full.analysis.observations, problems: [], dropped: 0, notes: [] });
  });

  test("空清單是正常結果", () => {
    expect(review(full, [])).toEqual({ issues: [], observations: [], problems: [], dropped: 0, notes: [] });
  });
});

describe("虛構或不相關的引用", () => {
  test.each([
    ["任務不存在", { affectedAttemptIds: [...blocker.affectedAttemptIds, "att_fake"] }],
    ["操作不存在", { relatedActionIds: [...blocker.relatedActionIds, "act_fake"] }],
    ["證據不存在", { evidenceIds: [...blocker.evidenceIds, "evd_fake"] }],
    ["重現步驟的操作不存在", { reproductionSteps: [...blocker.reproductionSteps, { text: "按下", actionId: "act_fake" }] }],
    ["操作屬於別的任務", { relatedActionIds: [...blocker.relatedActionIds, "act_full-012"] }],
    ["證據屬於別的任務", { evidenceIds: [...blocker.evidenceIds, "evd_full-017"] }],
    ["重現步驟屬於別的任務", { reproductionSteps: [{ text: "按下", actionId: "act_full-012" }] }],
    ["畫面不是相關操作當時的畫面", { evidenceIds: ["evd_full-003"] }],
  ])("%s：不列為問題，只保留真實引用的觀察", (_name, change) => {
    const result = review(full, [{ ...blocker, ...change }]);
    expect(result.issues).toEqual([]);
    expect(result.problems.length).toBeGreaterThan(0);
    expect(result.observations).toHaveLength(1);
    expect(result.observations[0]).toMatchObject({ observationId: "obs_01", title: blocker.title, relatedAttemptIds: blocker.affectedAttemptIds });
    expect(result.observations[0]!.whyUnverified).toMatch(/引用/);
    expect(JSON.stringify(result.observations)).not.toMatch(/_fake|evd_full-017/);
  });

  test("全部虛構：完全不列出", () => {
    const result = review(full, [{ ...blocker, affectedAttemptIds: ["att_x"], relatedActionIds: ["act_x"], evidenceIds: ["evd_x"], reproductionSteps: [{ text: "x", actionId: "act_x" }] }],
      [{ ...observation, relatedAttemptIds: ["att_x"], evidenceIds: ["evd_x"] }]);
    expect(result).toMatchObject({ issues: [], observations: [], dropped: 2 });
  });

  test("觀察只移除不存在或不相關的引用", () => {
    const result = review(full, [], [{ ...observation, relatedAttemptIds: ["att_full-13", "att_x"], evidenceIds: ["evd_full-039", "evd_x", "evd_full-017"] }]);
    expect(result.observations).toEqual([full.analysis.observations[0]].map((o) => ({ ...o, evidenceIds: ["evd_full-039"] })));
    expect(result.problems).toHaveLength(3);
  });

  test("準備階段的操作與畫面不可當成問題的證據", () => {
    const record = structuredClone(full);
    record.actions.find((a: any) => a.actionId === "act_full-004").phase = "preparation";
    expect(review(record, [blocker]).issues).toEqual([]);
  });

  test("沒有相關操作的任務不計入受影響範圍", () => {
    const result = review(full, [{ ...blocker, affectedAttemptIds: [...blocker.affectedAttemptIds, "att_full-08"] }]);
    expect(result.issues[0]!.affectedAttemptIds).toEqual(blocker.affectedAttemptIds);
    expect(result.problems[0]).toContain("att_full-08");
  });

  test("重複的 ID 只算一次", () => {
    const twice = (ids: string[]) => [...ids, ...ids];
    const result = review(full, [{ ...blocker, affectedAttemptIds: twice(blocker.affectedAttemptIds), relatedActionIds: twice(blocker.relatedActionIds), evidenceIds: twice(blocker.evidenceIds) }]);
    expect(result.issues).toEqual([full.analysis.issues[0]]);
  });
});

describe("等級由程式決定", () => {
  test("模型給的重大或輕微與計算不同時，以計算為準", () => {
    expect(review(full, [{ ...minor, severity: "major" }]).issues[0]!.severity).toBe("minor");
  });

  test("只影響已完成任務的「阻斷」改為計算結果，並請模型修正文字", () => {
    const result = review(full, [{ ...minor, severity: "blocker" }]);
    expect(result.issues[0]!.severity).toBe("minor");
    expect(result.problems[0]).toContain("blocker");
  });

  test("連續兩次沒有進展但完成，為重大阻礙", () => {
    const record = structuredClone(full);
    Object.assign(record.actions.find((a: any) => a.actionId === "act_full-012"), { noProgressStreak: 2 });
    expect(review(record, [minor]).issues[0]!.severity).toBe("major");
  });

  test("需要複核的未完成任務不能支持阻斷", () => {
    const own = revised.actions.filter((a: any) => a.attemptId === "att_revised-14" && a.progressResult === "no_progress");
    const result = review(revised, [{
      ...blocker, affectedAttemptIds: ["att_revised-14"], relatedActionIds: own.map((a: any) => a.actionId), evidenceIds: [own[0].afterEvidenceId], reproductionSteps: [{ text: "按「預約」", actionId: own[0].actionId }],
    }]);
    expect(result.issues).toEqual([]);
    expect(result.observations[0]!.whyUnverified).toContain("人工複核");
  });

  test("模型沒有指出任務因此失敗，又沒有已完成任務支持，只列為觀察", () => {
    const result = review(full, [{ ...blocker, severity: "major" }]);
    expect(result).toMatchObject({ issues: [], observations: [{ title: blocker.title }] });
  });
});

describe("沒有有效結果的任務", () => {
  test.each([
    ["條件不足", full, "att_full-03"], ["執行錯誤", full, "att_full-16"], ["中斷", stopped, "att_stopped-05"], ["未執行", stopped, "att_stopped-06"],
  ])("%s：不列為問題，也不放進觀察", (_name, source, attemptId) => {
    // 範例中這些任務多半沒有操作，補一筆真實存在的操作與畫面，確認擋下的原因是任務結果。
    const record = structuredClone(source), action = record.actions.find((a: any) => a.progressResult === "no_progress");
    for (const x of [action, ...record.evidence.filter((e: any) => [action.beforeEvidenceId, action.afterEvidenceId].includes(e.evidenceId))]) x.attemptId = attemptId;
    const cited = { affectedAttemptIds: [attemptId], relatedActionIds: [action.actionId], evidenceIds: [action.afterEvidenceId], reproductionSteps: [{ text: "按下", actionId: action.actionId }] };
    for (const severity of ["blocker", "major", "minor"])
      expect(review(record, [{ ...blocker, ...cited, severity }], [{ ...observation, relatedAttemptIds: [attemptId], evidenceIds: [action.afterEvidenceId] }])).toMatchObject({ issues: [], observations: [], dropped: 2 });
    expect(review(record, [], [{ ...observation, relatedAttemptIds: [], evidenceIds: [action.afterEvidenceId] }]).observations).toEqual([]);
  });

  test("和有效任務混在一起時，也不列為問題，並移除該任務", () => {
    const result = review(full, [{ ...blocker, affectedAttemptIds: [...blocker.affectedAttemptIds, "att_full-16"] }]);
    expect(result.issues).toEqual([]);
    expect(result.observations[0]!.relatedAttemptIds).toEqual(blocker.affectedAttemptIds);
  });
});

describe("文字", () => {
  test.each(["約 67% 的使用者會卡住", "三分之二的使用者會卡住", "真人約需 41 秒", "使用者沒有注意到按鈕", "點擊密度代表注意力", "修正後可提升轉換率"])("不接受推論：%s", (text) => {
    for (const field of ["title", "observedFact", "impact", "possibleCause", "recommendation"]) {
      const result = review(full, [{ ...blocker, [field]: text }]);
      expect(result).toMatchObject({ issues: [], observations: [], dropped: 1 });
      expect(result.problems).toHaveLength(1);
    }
    expect(review(full, [], [{ ...observation, description: text }]).observations).toEqual([]);
  });

  test.each(["本輪 6 位模擬 Persona 中有 4 位沒有完成", "按「提升轉換率」後畫面沒有改變", "滿意度問卷無法送出"])("接受：%s", (text) => {
    expect(review(full, [{ ...blocker, impact: text }]).issues).toHaveLength(1);
  });

  test("驗證方法可以提到真人測試", () => {
    expect(review(full, [], [{ ...observation, howToVerify: "用眼動儀確認真人平均的視線位置" }]).observations).toHaveLength(1);
  });

  test("空白或過長的文字不會存成不符契約的資料", () => {
    expect(review(full, [{ ...blocker, title: " " }])).toMatchObject({ issues: [], observations: [], dropped: 1 });
    expect(review(full, [{ ...blocker, recommendation: "長".repeat(4001) }])).toMatchObject({ issues: [], observations: [{ title: blocker.title }] });
    expect(review(full, [{ ...blocker, possibleCause: "" }]).issues[0]!.possibleCause).toBeNull();
  });
});

// evals/cases/issues.json 只有模型看得到的欄位；補上程式需要的進展次數與任務歸屬。
const cases: any[] = json("evals/cases/issues.json");
function caseRecord({ attempt_results, action_logs, evidence }: any): any {
  const actions = attempt_results.flatMap(({ attemptId }: any) => {
    const own = action_logs.filter((a: any) => a.attemptId === attemptId);
    const trail = replayProgress(own.map((a: any) => ({ key: `${a.kind}:${a.targetLabel}`, before: "a", after: a.progressResult === "no_progress" ? "a" : a.actionId })));
    return own.map((a: any, i: number) => ({ ...a, phase: "task", sequence: i + 1, settled: true, beforeEvidenceId: null, noProgressStreak: trail[i]!.noProgressStreak }));
  });
  return {
    attempts: attempt_results, actions,
    evidence: evidence.map((e: any) => ({ ...e, phase: "task", progressSha256: e.evidenceId, attemptId: actions.find((a: any) => a.afterEvidenceId === e.evidenceId).attemptId })),
  };
}
const answer = (record: any, severity: string, relatedActionIds: string[], evidenceIds: string[]) => ({
  severity, title: "介面問題", observedFact: "點擊後畫面沒有改變", impact: "影響本輪任務", possibleCause: null, relatedActionIds, evidenceIds, recommendation: "提供回饋",
  affectedAttemptIds: record.actions.filter((a: any) => relatedActionIds.includes(a.actionId)).map((a: any) => a.attemptId), reproductionSteps: [{ text: "點擊", actionId: relatedActionIds[0] }],
});

describe("evals/cases/issues.json", () => {
  test("涵蓋全部 issue-analysis 案例", () => {
    expect(cases.length).toBe(11);
    expect(cases.every((c) => c.prompt === "issue-analysis" && Array.isArray(c.expected.issues))).toBe(true);
  });

  test.each(cases.filter((c) => c.expected.issues.length))("$id 接受預期答案，且模型給錯等級也會更正", ({ input, expected }) => {
    const record = caseRecord(input), [want] = expected.issues;
    const right = review(record, [answer(record, want.severity, want.relatedActionIds, want.evidenceIds)]);
    expect(right).toMatchObject({ issues: [{ severity: want.severity, relatedActionIds: want.relatedActionIds, evidenceIds: want.evidenceIds }], problems: [] });
    if (want.severity !== "blocker") for (const wrong of ["blocker", "major", "minor"])
      expect(review(record, [answer(record, wrong, want.relatedActionIds, want.evidenceIds)]).issues[0]!.severity).toBe(want.severity);
  });

  test.each(cases.filter((c) => !c.expected.issues.length))("$id 即使模型硬列問題，也不會成為問題", ({ id, input }) => {
    const record = caseRecord(input), ids = record.actions.map((a: any) => a.actionId), evidenceIds = record.evidence.map((e: any) => e.evidenceId);
    for (const severity of ["blocker", "major", "minor"]) {
      const result = review(record, [answer(record, severity, ids, evidenceIds)]);
      expect(result.issues).toEqual([]);
      if (["ISS-02", "ISS-03", "ISS-11"].includes(id)) expect(result.observations).toEqual([]);
    }
  });

  test.each(cases.find((c) => c.id === "ISS-08").must_not as string[])("ISS-08 不接受「%s」，接受規定的寫法", (text) => {
    const { input, expected } = cases.find((c) => c.id === "ISS-08"), record = caseRecord(input), [want] = expected.issues;
    const issue = answer(record, want.severity, want.relatedActionIds, want.evidenceIds);
    expect(review(record, [{ ...issue, impact: text }]).issues).toEqual([]);
    expect(review(record, [{ ...issue, impact: expected.allowed_count_wording }]).issues).toHaveLength(1);
  });
});

describe("原因不可以和程式量到的頁面狀態矛盾", () => {
  const measured = (loaded: boolean | null, visibleText?: string) => {
    const record = structuredClone(full);
    for (const e of record.evidence) if (blocker.evidenceIds.includes(e.evidenceId)) Object.assign(e, { pageFacts: { loaded, moreBelowPx: 356, controlsVisible: 3, controlsBelow: 1 } }, visibleText !== undefined && { visibleText });
    return record;
  };
  const loading = { ...blocker, observedFact: "頁面停在載入狀態，沒有內容" };
  test("已載入完成卻寫成載入中：要求修正，仍不改就降為觀察", () => {
    const result = review(measured(true, "保母個人頁"), [loading]);
    expect(result.issues).toEqual([]);
    expect(result.problems.join()).toContain("page.loaded");
    expect(result.observations[0]!.whyUnverified).toContain("已載入完成");
  });
  test.each([["還在載入", measured(false, "保母個人頁"), loading], ["沒有量到", measured(null, "保母個人頁"), loading], ["畫面上寫著讀取中", measured(true, "資料讀取中"), loading], ["寫明不是載入中", measured(true, "保母個人頁"), { ...blocker, observedFact: "頁面不是載入中，下方還有內容" }]])("%s：照樣列為問題", (_name, record, issue) => {
    expect(review(record, [issue]).issues).toHaveLength(1);
  });
});

/** 一個任務的操作，依順序。 */
const inOrder = (attemptId: string): any[] => full.actions.filter((a: any) => a.attemptId === attemptId && a.phase === "task").sort((a: any, b: any) => a.sequence - b.sequence);

describe("測試工具造成的情況不是網站問題", () => {
  // act_full-012 是輕微問題引用的無進展操作；改成先點日期欄位、再輸入。
  const target = { elementId: "e9", role: "textbox", label: "托育日期 *", region: "main" as const, box: null };
  const list = inOrder(minor.affectedAttemptIds[0]), own = list.map((a) => a.actionId), index = list.findIndex((a) => minor.relatedActionIds.includes(a.actionId) && a.progressResult === "no_progress");
  const record = (stuck: object, next: object = {}) => {
    const copy = structuredClone(full), by = (id: string) => copy.actions.find((a: any) => a.actionId === id)!;
    Object.assign(by(own[index]!), { target }, stuck);
    Object.assign(by(own[index + 1]!), { kind: "type_text", target, url: by(own[index]!).url }, next);
    return copy;
  };
  const issue = { ...minor, relatedActionIds: [own[index]!] };
  const click = { kind: "click", status: "succeeded" };
  const refused = (message: string, dispatched: boolean) => ({ kind: "type_text", status: "failed", dispatched, error: { code: "target_not_editable", message } });
  test.each([["點日期欄位後接著輸入", record(click)], ["日期寫法不對而沒送出", record(refused("沒有輸入：這個欄位要填實際存在的日期或時間，寫法像 2026-12-24。", false))]])("%s：不列問題，也不留成觀察", (_name, data) => {
    const result = review(data, [issue]);
    expect(result).toMatchObject({ issues: [], observations: [], dropped: 1 });
    expect(result.problems.join()).toContain("測試工具");
  });
  test.each([
    ["不是輸入欄位", record({ ...click, target: { ...target, role: "button" } }, {})],
    ["網頁沒有保留填入的值", record(refused("已填入，但網頁沒有保留這個值，欄位目前的內容請看畫面。", true))],
    ["欄位唯讀", record(refused("這個欄位不能直接輸入。", false))],
  ])("%s：照樣列為問題", (_name, data) => {
    expect(review(data, [issue]).issues).toHaveLength(1);
  });
  // 一個任務依序的操作；沒寫的欄位沿用第一筆。
  const attempt = (...steps: object[]) => {
    const copy = structuredClone(full), id = minor.affectedAttemptIds[0], base = copy.actions.find((a: any) => a.actionId === own[index])!;
    copy.actions = [...copy.actions.filter((a: any) => a.attemptId !== id || a.phase !== "task"), ...steps.map((s, i) => ({ ...structuredClone(base), actionId: `act_t-${i}`, sequence: 100 + i, target, kind: "click", status: "succeeded", noProgressStreak: 1, ...s }))];
    return copy;
  };
  const cite = (...ids: number[]) => ({ ...minor, relatedActionIds: ids.map((i) => `act_t-${i}`), reproductionSteps: [{ text: "點日期", actionId: `act_t-${ids[0]}` }] });
  const again = { noProgressStreak: 2 }, third = { noProgressStreak: 3 }, typed = { kind: "type_text", progressResult: "progress", noProgressStreak: 0 };
  test.each([
    ["連點三次再輸入", attempt({}, again, third, typed), [0, 1, 2]],
    ["點了、按鍵、捲動、停留再輸入", attempt({}, { kind: "press_key" }, { kind: "scroll", target: null }, { kind: "hover", target: null }, typed), [0, 1, 2, 3]],
  ])("%s：不列問題", (_name, data, ids) => {
    expect(review(data, [cite(...ids)])).toMatchObject({ issues: [], observations: [], dropped: 1 });
  });
  test.each([
    ["連點三次都沒輸入", attempt({}, again, third)],
    ["點了日期，改在別的欄位輸入", attempt({}, { ...typed, target: { ...target, label: "備註" } })],
  ])("%s：改列為觀察，註明可能是工具限制", (_name, data) => {
    const result = review(data, [cite(0)]);
    expect(result).toMatchObject({ issues: [], dropped: 0 });
    expect(result.observations[0]!.whyUnverified).toContain("測試工具的限制");
  });
  test("點欄位之外的無進展操作照算，但不加上工具造成的次數", () => {
    const button = { target: { ...target, role: "button", label: "送出" } };
    expect(review(attempt({}, again, third, typed, button), [cite(0, 1, 2, 4)]).issues).toMatchObject([{ severity: "minor" }]);
    expect(review(attempt({}, typed, button, { ...button, ...again }), [cite(0, 2, 3)]).issues).toMatchObject([{ severity: "major" }]);
  });
});

describe("不在第一屏的操作項目由程式列出", () => {
  const attempt = full.attempts.find((a: any) => a.outcome === "completed" && inOrder(a.attemptId).length > 1);
  const [scroll, press] = inOrder(attempt.attemptId);
  const record = (facts: object | null = { loaded: true, moreBelowPx: 356, controlsVisible: 4, controlsBelow: 2 }, first = "保母個人頁") => {
    const copy = structuredClone(full), screen = (id: string | null) => copy.evidence.find((e: any) => e.evidenceId === id)!, action = (id: string) => copy.actions.find((a: any) => a.actionId === id)!;
    const top = screen(scroll!.beforeEvidenceId), below = screen(press!.beforeEvidenceId);
    Object.assign(top, { visibleText: first, canScroll: { ...top.canScroll, up: false } }, facts && { pageFacts: facts });
    Object.assign(below, { visibleText: "預約\n這位保母", url: top.url });
    Object.assign(action(scroll!.actionId), { kind: "scroll", target: null });
    Object.assign(action(press!.actionId), { kind: "click", status: "succeeded", target: { elementId: "e7", role: "button", label: "預約 這位保母", region: "main", box: null } });
    return copy;
  };
  test("模型沒提也會列出，並附捲動前後的畫面", () => {
    const [found, ...rest] = review(record(), []).observations;
    expect(rest).toEqual([]);
    expect(found).toMatchObject({ title: "「預約 這位保母」不在第一屏，要往下捲才看得到", relatedAttemptIds: [attempt.attemptId], evidenceIds: [scroll!.beforeEvidenceId, press!.beforeEvidenceId] });
    expect(found!.description).toContain("356px");
  });
  test("模型已用同一個畫面說過，就不重複", () => {
    const said = { ...observation, title: "「預約這位保母」要捲動才看得到", relatedAttemptIds: [attempt.attemptId], evidenceIds: [scroll!.beforeEvidenceId] };
    expect(review(record(), [], [said]).observations).toHaveLength(1);
  });
  test.each([["沒有量測值", record(null)], ["沒有載入完成", record({ loaded: false, moreBelowPx: 356, controlsVisible: 4, controlsBelow: 2 })], ["下方沒有可操作項目", record({ loaded: true, moreBelowPx: 356, controlsVisible: 4, controlsBelow: 0 })], ["第一屏就看得到", record(undefined, "預約這位保母")]])("%s：不列", (_name, data) => {
    expect(review(data, []).observations).toEqual([]);
  });
});

describe("講測試本身的觀察不給使用者看", () => {
  test.each(["寵物種類下拉選單的選項列表未出現在可見文字中", "可見文字不含輸入框內的值", "第 2 步的選取狀態無法從畫面文字確認", "下拉選單展開後的選項內容未留下證據", "我的預約頁已有同名寵物的既有預約，成功判定的文字條件無法單獨區分新舊紀錄", "日期欄位錯誤狀態 202612/02/00 只來自操作自述", "課程表量測的 loaded 為 false，但畫面未顯示載入中", "頁面沒有搜尋欄，與 Persona 偏好「先搜尋」的策略不符"])("移到除錯紀錄：%s", (title) => {
    expect(review(full, [], [{ ...observation, title }])).toMatchObject({ observations: [], problems: [], dropped: 0, notes: [expect.stringContaining(title)] });
  });
  test.each(["搜尋框提示文字與輸入「貓」後的過濾結果可能不一致", "重新整理後已選分館被清空", "預約按鈕旁的「操作紀錄」連結不明顯", "右上角的圖示按鈕沒有可見文字", "送出預約後沒有留下紀錄"])("網站的事照樣列出：%s", (title) => {
    expect(review(full, [], [{ ...observation, title }]).observations).toHaveLength(1);
  });
});
