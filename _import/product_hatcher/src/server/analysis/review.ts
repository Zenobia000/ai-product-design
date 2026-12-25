// 核對模型輸出：引用必須真實且互相對應，等級由程式計算；不符的不列為問題，也不補造。
import { validator } from "../../shared/contracts.ts";
import { friction, frictionLevel, returnedActionIds, toolEffects } from "../../shared/derive.ts";
import type { ActionEvent } from "../../shared/generated/action-event.schema.d.ts";
import type { Issue, Observation } from "../../shared/generated/analysis.schema.d.ts";
import type { Evidence } from "../../shared/generated/evidence.schema.d.ts";
import type { Analysis as Draft } from "../../shared/generated/model-outputs.schema.d.ts";
import type { TaskAttempt } from "../../shared/generated/task-attempt.schema.d.ts";
import type { RunRecord } from "./record.ts";

export type Review = {
  issues: Issue[];
  observations: Observation[];
  /** 給模型修正用的說明；空陣列代表全部通過。 */
  problems: string[];
  /** 完全沒有列出的項目數。 */
  dropped: number;
  /** 講測試紀錄或任務設定、不是講網站的觀察。不給使用者看，只供除錯。 */
  notes: string[];
};

const isIssue = validator<Issue>("analysis.schema.json#/$defs/issue"), isObservation = validator<Observation>("analysis.schema.json#/$defs/observation");

/** 條件不足、執行錯誤、中斷與未執行的任務不能支持問題，也不列入待驗證觀察。 */
export const canSupportIssue = (a: Pick<TaskAttempt, "scheduleStatus" | "outcome">): boolean =>
  a.scheduleStatus === "finished" && (a.outcome === "completed" || a.outcome === "not_completed");

// docs/ai/issue-classification.md 第 5 節禁止的推論。引號內是畫面原文，不檢查。
const FORBIDDEN = [
  /(\d|[０-９])\s*[%％]\s*的?\s*(真實|實際)?(使用者|用戶|真人|訪客|人)/, /(成|分之[一二三四五六七八九十]+)的?(使用者|用戶|真人|訪客)/,
  /注意力|視線/, /(使用者|用戶|真人|人們)(都|也)?(沒有|沒|不會|未)注意到/, /真人(平均|大約|約|通常|會|也會|需要|感到|覺得)/,
  /(提高|提升|降低|影響|預測|增加|減少)[^，。；]{0,6}(轉換率|滿意度)/,
];
export const overclaims = (...texts: (string | null)[]) => texts.some((text) => text !== null && FORBIDDEN.some((pattern) => pattern.test(text.replace(/「[^」]*」/g, "「」"))));

/** 把原因寫成「還在載入」。先去掉「不是載入中」這類否定的說法。 */
const LOADING = /(停在|停留在|卡在|仍在|還在|一直|正在|持續)[^，。；]{0,6}載入|載入(中|畫面|狀態|圖示|動畫)|(沒有|未|無法|尚未|沒)(成功|完成|完整|正常)?載入|loading/i;
export const claimsLoading = (...texts: (string | null)[]) => texts.some((text) => text !== null && LOADING.test(text.replace(/(不是|並非|不屬於|並未|沒有)(因為|停在|卡在|還在|仍在)[^，。；]*|(不是|並非|不屬於)[^，。；]*/g, "")));
/** 程式量到網頁已載入完成，畫面上也沒有載入或讀取的字，就不能把原因寫成載入中。沒有量到的畫面不列入判斷，但至少要有一張量到。 */
const loadingDisproved = (screens: Evidence[]) => screens.some((e) => e.pageFacts?.loaded === true) && screens.every((e) => e.pageFacts?.loaded !== false && !/載入|讀取|loading/i.test(e.visibleText));

/** 標題在講測試紀錄或任務設定，不是網站的事。只看標題：說明裡常順帶提到，但主題仍是網站。 */
const ABOUT_THE_TEST = /(可見|畫面)文字(中|不含|不包含|未包含|沒有包含|未列出|沒有列出)|(無法|不能)從(可見|畫面)文字|文字證據|(沒有|未)留下證據|操作(模型)?自述|成功(判定|條件)|(targetLabel|modelReason|progressResult|visibleText|loaded|no_progress|not_found)|策略/i;
export const aboutTheTest = (title: string) => ABOUT_THE_TEST.test(title.replace(/「[^」]*」/g, "「」"));

/** 任務用到、但捲動前不在視窗內的操作項目。由程式依量測值列出，不靠模型想起來；模型已用同一個畫面說過的不重複。 */
function belowFirstScreen({ attempts, actions, evidence }: Pick<RunRecord, "attempts" | "actions" | "evidence">, said: { text: string; evidenceIds: string[] }[]): Omit<Observation, "observationId">[] {
  const screens = new Map<string | null, Evidence>(evidence.map((e) => [e.evidenceId, e])), plain = (text: string) => text.replace(/\s+/g, "");
  const found = new Map<string, { attempt: TaskAttempt; first: Evidence; then: Evidence }[]>();
  for (const attempt of attempts.filter(canSupportIssue)) {
    let first: Evidence | null = null;
    for (const a of actions.filter((x) => x.attemptId === attempt.attemptId && x.phase === "task").sort((x, y) => x.sequence - y.sequence)) {
      const before = screens.get(a.beforeEvidenceId);
      if (a.kind === "scroll") {
        // 只從頁面最上方、已載入完成、而且量到下方還有可操作項目的畫面開始算。
        if (!first && before?.pageFacts?.loaded === true && before.pageFacts.controlsBelow && !before.canScroll.up) first = before;
        continue;
      }
      const label = a.target?.label && plain(a.target.label);
      if (first && before && label && a.status === "succeeded" && first.url === before.url && !plain(first.visibleText).includes(label) && plain(before.visibleText).includes(label))
        found.set(a.target!.label!, [...found.get(a.target!.label!) ?? [], { attempt, first, then: before }]);
      first = null;
    }
  }
  return [...found].filter(([label, seen]) => !said.some((s) => (plain(s.text).includes(plain(label)) || /第一屏|首屏|首個畫面|視窗下方|捲動/.test(s.text)) && seen.some((x) => s.evidenceIds.includes(x.first.evidenceId)))).slice(0, 3).map(([label, seen]) => ({
    title: `「${label.slice(0, 60)}」不在第一屏，要往下捲才看得到`,
    description: `程式量測：捲動前的視窗內沒有「${label.slice(0, 60)}」，下方還有約 ${seen[0]!.first.pageFacts!.moreBelowPx}px 的內容與 ${seen[0]!.first.pageFacts!.controlsBelow} 個可操作項目。本輪 ${new Set(seen.map((x) => x.attempt.personaId)).size} 位模擬 Persona 往下捲動後才操作到它。`,
    whyUnverified: "這裡只量到位置，無法判斷真人會不會因此找不到。", howToVerify: "在真人測試中觀察參與者能不能自己找到，並用常見的螢幕高度各看一次。",
    relatedAttemptIds: unique(seen.map((x) => x.attempt.attemptId)), evidenceIds: unique(seen.flatMap((x) => [x.first.evidenceId, x.then.evidenceId])),
  }));
}

const unique = (ids: string[]) => [...new Set(ids)];
const number = (n: number) => String(n).padStart(2, "0");

export function reviewDraft(draft: Draft, { attempts, actions, evidence }: Pick<RunRecord, "attempts" | "actions" | "evidence">): Review {
  const attemptById = new Map(attempts.map((a) => [a.attemptId, a]));
  const actionById = new Map(actions.filter((a) => a.phase === "task").map((a) => [a.actionId, a]));
  const screenById = new Map(evidence.filter((e) => e.phase === "task").map((e) => [e.evidenceId, e]));
  const evidenceById = new Map<string | null, Evidence>(evidence.map((e) => [e.evidenceId, e]));
  const review: Review = { issues: [], observations: [], problems: [], dropped: 0, notes: [] };

  function addObservation(value: Omit<Observation, "observationId">): boolean {
    const observation = { observationId: `obs_${number(review.observations.length + 1)}`, ...value };
    if (!isObservation(observation)) return false;
    review.observations.push(observation);
    return true;
  }

  const taskActions = (attemptId: string) => actions.filter((x) => x.attemptId === attemptId && x.phase === "task").sort((x, y) => x.sequence - y.sequence);
  /** 引用的操作中，沒有進展或走回頭路的都只是工具造成的；其中有點了欄位卻一直沒輸入的，是 onlyClicked。 */
  function onlyToolEffects(affected: TaskAttempt[], related: ActionEvent[]): "certain" | "onlyClicked" | null {
    const certain = new Set<string>(), onlyClicked = new Set<string>(), back = new Set<string>();
    for (const { attemptId } of affected) {
      const all = taskActions(attemptId);
      const found = toolEffects(all);
      for (const id of found.certain) certain.add(id);
      for (const id of found.onlyClicked) onlyClicked.add(id);
      for (const id of returnedActionIds(all, evidenceById)) back.add(id);
    }
    const stuck = related.filter((x) => x.progressResult === "no_progress" || back.has(x.actionId));
    if (!stuck.length || !stuck.every((x) => certain.has(x.actionId) || onlyClicked.has(x.actionId))) return null;
    return stuck.some((x) => onlyClicked.has(x.actionId)) ? "onlyClicked" : "certain";
  }

  /** 「阻斷」需要模型指出它造成任務失敗，並有不需複核的未完成任務；其餘等級只看已完成任務的多餘操作（規則 R12）。 */
  function severityOf(claimed: Issue["severity"], affected: TaskAttempt[], related: ActionEvent[]): Issue["severity"] | null {
    if (claimed === "blocker" && affected.some((a) => a.outcome === "not_completed" && !a.reviewReasons.length)) return "blocker";
    const levels = affected.filter((a) => a.outcome === "completed").map(({ attemptId }) => {
      return frictionLevel(friction(related.filter((x) => x.attemptId === attemptId), taskActions(attemptId), evidenceById));
    });
    return levels.includes("major") ? "major" : levels.includes("minor") ? "minor" : null;
  }

  for (const [index, item] of draft.issues.entries()) {
    const tell = (text: string) => review.problems.push(`issues[${index}]：${text}`);
    // 任何一個原因成立，就不列為問題。文字會顯示在 whyUnverified。
    const reasons = new Set<string>();
    const reject = (reason: string, text: string) => { reasons.add(reason); tell(text); };
    const wrongReference = "AI 引用的任務、操作或畫面有一部分與紀錄不符，已移除不符的引用，無法確認這段描述。";

    const claimed = unique(item.affectedAttemptIds);
    for (const id of claimed) {
      const attempt = attemptById.get(id);
      if (!attempt) reject(wrongReference, `affectedAttemptIds 的 ${JSON.stringify(id)} 不存在`);
      else if (!canSupportIssue(attempt)) reject("部分相關任務沒有有效結果，不能用來支持問題。", `${id} 是條件不足、執行錯誤、中斷或未執行的任務，不能支持問題`);
    }
    const eligible = claimed.flatMap((id) => attemptById.get(id) ?? []).filter(canSupportIssue);
    const owned = <T extends { attemptId: string }>(field: string, id: string, known: ReadonlyMap<string, T>): T[] => {
      const found = known.get(id);
      if (found && eligible.some((a) => a.attemptId === found.attemptId)) return [found];
      reject(wrongReference, `${field} 的 ${JSON.stringify(id)} ${found ? "不屬於受影響的任務" : "不存在"}`);
      return [];
    };
    const related = unique(item.relatedActionIds).flatMap((id) => owned("relatedActionIds", id, actionById));
    const screens = unique(item.evidenceIds).flatMap((id) => owned("evidenceIds", id, screenById));
    const steps = item.reproductionSteps.filter((step) => owned("reproductionSteps", step.actionId, actionById).length);

    // 沒有相關操作的任務看不出受影響，不計入受影響範圍。
    const affected = eligible.filter((a) => related.some((x) => x.attemptId === a.attemptId));
    for (const a of eligible) if (!affected.includes(a)) tell(`relatedActionIds 沒有 ${a.attemptId} 的操作，請補上或移除這個任務`);
    const inScope = (id: string | undefined) => affected.some((a) => a.attemptId === id);
    const shown = screens.filter((e) => inScope(e.attemptId)), told = steps.filter((s) => inScope(actionById.get(s.actionId)?.attemptId));
    if (!shown.some((e) => related.some((a) => a.beforeEvidenceId === e.evidenceId || a.afterEvidenceId === e.evidenceId)))
      reject("引用的畫面不是相關操作當時的畫面，無法互相印證。", "evidenceIds 沒有任何一個是 relatedActionIds 操作當時的畫面");

    const ours = onlyToolEffects(affected, related), severity = ours ? null : severityOf(item.severity, affected, related);
    if (ours === "onlyClicked") reject("AI 點了輸入欄位，但一直沒有在裡面輸入。點欄位本來就只會取得焦點，這可能是測試工具的限制，不一定是網站問題。",
      "引用的操作只是點了輸入欄位、之後沒有輸入，不能證明網站有問題，請改列為待驗證觀察，並註明可能是測試工具的限制");
    else if (ours) reject("", "引用的無進展操作都是測試工具造成的：點輸入欄位本來就只會取得焦點，或日期寫法不對而沒有送出。這不是網站問題，請移除；網站自己有錯誤提示時，才引用出現提示的操作");
    else if (!severity) reject(eligible.some((a) => a.reviewReasons.length) ? "相關任務的結果需要人工複核，還不能確定是介面造成。" : "紀錄中的操作不足以判定影響程度。", "引用的任務與操作不足以支持任何等級，請改列為待驗證觀察");
    else if (item.severity === "blocker" && severity !== "blocker") tell(`引用的任務不能支持 blocker，依操作計算為 ${severity}`);
    const overclaimed = overclaims(item.title, item.observedFact, item.impact, item.possibleCause, item.recommendation, ...item.reproductionSteps.map((s) => s.text));
    if (overclaimed) reject("", "文字推論了真人的比例、注意力、感受、時間或轉換率，請只寫本輪模擬測試的紀錄");

    if (loadingDisproved(shown) && claimsLoading(item.title, item.observedFact, item.impact, item.possibleCause))
      reject("描述把原因寫成頁面還在載入，但程式量到這些畫面都已載入完成，原因不可信。", "引用的畫面量到的 page.loaded 都是 true，畫面上也沒有載入的字，不能寫成載入中；請依 page 的其他數值與截圖重寫，或改列為待驗證觀察");

    if (!reasons.size && severity) {
      const issue = {
        issueId: `iss_${number(review.issues.length + 1)}`, severity, title: item.title, observedFact: item.observedFact, impact: item.impact, possibleCause: item.possibleCause?.trim() ? item.possibleCause : null,
        affectedAttemptIds: affected.map((a) => a.attemptId), relatedActionIds: related.map((a) => a.actionId), reproductionSteps: told.map(({ text, actionId }) => ({ text, actionId })),
        evidenceIds: shown.map((e) => e.evidenceId), recommendation: item.recommendation,
      };
      if (isIssue(issue)) { review.issues.push(issue); continue; }
      reject("內容格式不完整，無法列為問題。", "文字空白、過長，或缺少受影響任務的重現步驟");
    }
    // 還有真實紀錄可以對照的，降為待驗證觀察；其餘不列出。
    const kept = !overclaimed && ours !== "certain" && related.length + screens.length > 0 && addObservation({
      title: item.title, description: item.observedFact, whyUnverified: [...reasons].join(""), howToVerify: "對照相關任務的操作紀錄與畫面，或用相同任務再測一次，確認是否再次發生。",
      relatedAttemptIds: eligible.map((a) => a.attemptId), evidenceIds: screens.map((e) => e.evidenceId),
    });
    if (!kept) review.dropped++;
  }

  for (const [index, item] of draft.observations.entries()) {
    if (aboutTheTest(item.title)) { review.notes.push(`${item.title}：${item.description}`); continue; }
    const tell = (text: string) => review.problems.push(`observations[${index}]：${text}`);
    const claimed = unique(item.relatedAttemptIds), cited = unique(item.evidenceIds);
    for (const id of claimed) if (!attemptById.has(id)) tell(`relatedAttemptIds 的 ${JSON.stringify(id)} 不存在`);
    const relatedAttemptIds = claimed.filter((id) => { const a = attemptById.get(id); return a && canSupportIssue(a); });
    const evidenceIds = cited.filter((id) => {
      const screen = screenById.get(id), attempt = screen && attemptById.get(screen.attemptId);
      if (!screen || (claimed.length && !claimed.includes(screen.attemptId))) tell(`evidenceIds 的 ${JSON.stringify(id)} ${screen ? "不屬於相關的任務" : "不存在"}`);
      return attempt && canSupportIssue(attempt) && (!claimed.length || claimed.includes(attempt.attemptId));
    });
    const overclaimed = overclaims(item.title, item.description);
    if (overclaimed) tell("文字推論了真人的比例、注意力、感受、時間或轉換率，請只寫本輪模擬測試的紀錄");
    if (loadingDisproved(evidenceIds.map((id) => screenById.get(id)!)) && claimsLoading(item.title, item.description)) tell("引用的畫面量到的 page.loaded 都是 true，畫面上也沒有載入的字，不能寫成載入中；請重寫");
    const unsupported = claimed.length + cited.length > 0 && relatedAttemptIds.length + evidenceIds.length === 0;
    const { title, description, whyUnverified, howToVerify } = item;
    if (overclaimed || unsupported || !addObservation({ title, description, whyUnverified, howToVerify, relatedAttemptIds, evidenceIds })) {
      if (!overclaimed && !unsupported) tell("文字空白或過長");
      review.dropped++;
    }
  }
  const said = [...review.issues.map((i) => ({ text: i.title + i.observedFact, evidenceIds: i.evidenceIds })), ...review.observations.map((o) => ({ text: o.title + o.description, evidenceIds: o.evidenceIds }))];
  for (const fact of belowFirstScreen({ attempts, actions, evidence }, said)) addObservation(fact);
  return review;
}
