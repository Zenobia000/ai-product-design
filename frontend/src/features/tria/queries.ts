/** tria 模組的查詢（TRIA 草案 §3；本模組唯一呼叫 api client 的地方）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api/client";
import { ApiError } from "../../api/errors";
import type {
  DemoAccount,
  Evidence,
  EvidenceInput,
  IssueOut,
  JudgedVerdict,
  Judgment,
  Ref,
  Round,
  TestPlanSummary,
} from "../../api/manual";

export const triaKeys = {
  issues: (pid: string) => ["projects", pid, "issues"] as const,
  issue: (pid: string, id: string) => ["projects", pid, "issues", id] as const,
  evidence: (pid: string) => ["projects", pid, "evidence"] as const,
  rounds: (pid: string) => ["projects", pid, "rounds"] as const,
  plans: (pid: string) => ["projects", pid, "test-plans"] as const,
};

export function useIssues(pid: string) {
  return useQuery({
    queryKey: triaKeys.issues(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/issues", { params: { path: { project_id: pid } } });
      return (data?.items ?? []) as IssueOut[];
    },
  });
}

export function useIssue(pid: string, issueId: string) {
  return useQuery({
    queryKey: triaKeys.issue(pid, issueId),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/issues/{issue_id}", {
        params: { path: { project_id: pid, issue_id: issueId } },
      });
      return data as IssueOut;
    },
  });
}

export function useHumanEvidence(pid: string) {
  return useQuery({
    queryKey: triaKeys.evidence(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/evidence", {
        params: { path: { project_id: pid }, query: { kind: "human_observation" } },
      });
      return (data?.items ?? []) as Evidence[];
    },
  });
}

/** CORE GET …/rounds（T39c）。路徑已在 OpenAPI；回應目前是 dict（沒有 response_model），
 *  型別沿用 manual.ts 的 Round。TODO(gen)：CORE 補回應模型後改用產生的型別。 */
export function useRounds(pid: string) {
  return useQuery({
    queryKey: triaKeys.rounds(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/rounds", { params: { path: { project_id: pid } } });
      return ((data as { items?: Round[] } | undefined)?.items ?? []) as Round[];
    },
  });
}

/** 研究問題或任務＝測試計畫（TRIA 草案 D9：demo 限定 TestPlan）。 */
export function usePlanOptions(pid: string) {
  return useQuery({
    queryKey: triaKeys.plans(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/test-plans", { params: { path: { project_id: pid } } });
      return (data?.items ?? []) as TestPlanSummary[];
    },
  });
}

export function useReviewers() {
  return useQuery({
    queryKey: ["demo-accounts"],
    queryFn: async () => {
      const { data } = await api.GET("/demo/accounts");
      return ((data as { accounts?: DemoAccount[] } | undefined)?.accounts ?? []) as DemoAccount[];
    },
    staleTime: Infinity,
  });
}

export interface RegisterInput {
  evidence: EvidenceInput;
  /** 要連結的候選問題（取目前查到的版本當 expected_prev_version） */
  linkIssues: IssueOut[];
  idempotencyKey: string;
}

/** 登錄真人證據，再逐一連結到候選問題。
 *  證據建立帶冪等鍵：連結失敗後重試，同一把鍵會拿回同一筆證據，不會多建。
 *  連結是寫問題的新版本；版本已被別人推進（stale／conflict）時重抓最新版再試一次。 */
export function useRegisterEvidence(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ evidence, linkIssues, idempotencyKey }: RegisterInput) => {
      const { data } = await api.POST("/api/v1/projects/{project_id}/evidence", {
        params: { path: { project_id: pid } },
        body: evidence,
        headers: { "Idempotency-Key": idempotencyKey },
      });
      const created = data as Evidence;
      const ref: Ref = { id: created.id, version: created.version };
      for (const issue of linkIssues) {
        if (issue.evidence_ids?.some((e) => e.id === ref.id)) continue;
        await linkWithRetry(pid, issue, ref);
      }
      return created;
    },
    onSettled: () => {
      qc.invalidateQueries({ queryKey: triaKeys.evidence(pid) });
      qc.invalidateQueries({ queryKey: triaKeys.issues(pid) });
    },
  });
}

async function linkWithRetry(pid: string, issue: IssueOut, ref: Ref) {
  const link = (expected: number) =>
    api.POST("/api/v1/projects/{project_id}/issues/{issue_id}/evidence-links", {
      params: { path: { project_id: pid, issue_id: issue.id } },
      body: { evidence_ref: ref, expected_prev_version: expected },
    });
  try {
    await link(issue.version);
  } catch (e) {
    if (!(e instanceof ApiError && e.isConflict)) throw e;
    const { data } = await api.GET("/api/v1/projects/{project_id}/issues/{issue_id}", {
      params: { path: { project_id: pid, issue_id: issue.id } },
    });
    const latest = data as IssueOut;
    if (latest.evidence_ids?.some((x) => x.id === ref.id)) return;
    await link(latest.version);
  }
}

export interface JudgeInput {
  issue: IssueOut;
  verdict: JudgedVerdict;
  reason: string;
  evidenceIds: Ref[];
  idempotencyKey: string;
}

export function useJudge(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ issue, verdict, reason, evidenceIds, idempotencyKey }: JudgeInput) => {
      const { data } = await api.POST("/api/v1/projects/{project_id}/issues/{issue_id}/judgments", {
        params: { path: { project_id: pid, issue_id: issue.id } },
        body: { issue_ref: { id: issue.id, version: issue.version }, verdict, reason, evidence_ids: evidenceIds },
        headers: { "Idempotency-Key": idempotencyKey },
      });
      return data as Judgment;
    },
    onSuccess: (_d, v) => {
      qc.invalidateQueries({ queryKey: triaKeys.issues(pid) });
      qc.invalidateQueries({ queryKey: triaKeys.issue(pid, v.issue.id) });
    },
  });
}
