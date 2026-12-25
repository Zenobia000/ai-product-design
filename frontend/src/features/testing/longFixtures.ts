/** 示範專案 demo-long：真資料常見的長度（6 位人設、12 個問題、4 輪、長文字），用來看版面撐不撐得住。 */
import type { Schemas } from "../../shared/api/types";
import { personaSet, testPlan, testReport, testRun, type DemoRunId } from "./fixtures";

const LONG = "第一次使用這個服務，習慣先看完整頁面再決定要不要點，遇到看不懂的詞會停下來想很久，也常常回到上一頁重新確認自己是不是走錯地方。";
const URL_LIKE = "https://example.invalid/a/very/long/path/without/any/spaces/that/should/still/wrap/inside/the/card";
const N = [1, 2, 3, 4, 5, 6];
const nth = <T,>(list: T[], i: number) => list[i % list.length]!;

export function longPersonas(): Schemas["PersonaSet"] {
  const base = personaSet("confirmed");
  return {
    ...base,
    personas: N.map((n) => ({ ...nth(base.personas, 0), id: `per_demo-${n}`, name: n === 3 ? "名字特別長的範例人設三號（週末才有空的照顧者）" : `範例人設 ${n}`, background: LONG, goal: `${LONG}${n === 4 ? URL_LIKE : ""}` })),
  };
}

export function longPlan(): Schemas["TestPlan"] {
  const base = testPlan("confirmed");
  return { ...base, tasks: N.slice(0, 5).map((n) => ({ ...nth(base.tasks, 0), id: `tsk_demo-${n}`, name: `任務 ${n}：預約座位並確認通知方式`, goal: LONG })) };
}

export const LONG_RUNS: DemoRunId[] = ["run_demo-stopped", "run_demo-completed", "run_demo-mobile", "run_demo-running"];

export function longRun(id: DemoRunId): Schemas["Run"] {
  const run = testRun(id);
  const personas = longPersonas().personas.map((p, i) => ({ ...nth(run.progress.personas, i), persona_id: p.id, name: p.name, tasks_total: 5, tasks_done: i % 5 }));
  return { ...run, progress: { ...run.progress, personas, last_reason: run.progress.last_reason && LONG } };
}

export function longReport(id: DemoRunId): Schemas["Report"] {
  const report = testReport(id);
  const personas = longPersonas().personas;
  const issue = report.issues[0];
  const marker = issue?.markers[0];
  return {
    ...report,
    results: personas.map((p, i) => ({ ...nth(report.results, i), attempt_id: `att_${p.id}`, persona_id: p.id, persona_name: p.name, message: LONG })),
    issues: issue && marker ? Array.from({ length: 12 }, (_, i) => ({
      ...issue, id: `iss_demo-${i + 1}`, severity: nth(["blocker", "major", "minor"] as const, i),
      title: i === 1 ? `找不到預約入口，而且「空間服務」「場地租借」「座位管理」三個名稱看起來都可能是（第 ${i + 1} 個）` : `範例問題 ${i + 1}`,
      observed_fact: LONG, impact: LONG, possible_cause: LONG, recommendation: i === 2 ? URL_LIKE : LONG,
      affected_persona_ids: personas.slice(0, 1 + (i % 6)).map((p) => p.id),
      markers: [{ ...marker, point: { x: marker.point.x + (i % 4) * 30 - 45, y: marker.point.y + Math.floor(i / 4) * 30 } }],
    })) : [],
    actions: Array.from({ length: 40 }, (_, i) => ({ ...nth(report.actions, i), action_id: `act_demo-${i + 1}`, persona_id: nth(personas, i).id, sequence: i + 1, model_reason: LONG })),
  };
}
