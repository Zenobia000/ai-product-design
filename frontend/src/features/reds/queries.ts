/** reds 模組的查詢（REDS 草案 §3；本模組唯一呼叫 api client 的地方）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api/client";
import type { Evidence, IssueOut, PrototypeVersion, ProposalInput, ProposalOut, Ref } from "../../api/manual";

export const redsKeys = {
  proposals: (pid: string) => ["projects", pid, "proposals"] as const,
  proposal: (pid: string, id: string) => ["projects", pid, "proposals", id] as const,
  issues: (pid: string) => ["projects", pid, "issues"] as const,
  evidence: (pid: string) => ["projects", pid, "evidence"] as const,
};

export function useProposals(pid: string) {
  return useQuery({
    queryKey: redsKeys.proposals(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/proposals", { params: { path: { project_id: pid } } });
      return (data?.items ?? []) as ProposalOut[];
    },
  });
}

export function useProposal(pid: string, id: string) {
  return useQuery({
    queryKey: redsKeys.proposal(pid, id),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/proposals/{proposal_id}", {
        params: { path: { project_id: pid, proposal_id: id } },
      });
      return data as ProposalOut;
    },
  });
}

/** 判定結果（R1 入口）與方案頁的問題資訊：讀 TRIA 的問題清單。 */
export function useIssueList(pid: string) {
  return useQuery({
    queryKey: redsKeys.issues(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/issues", { params: { path: { project_id: pid } } });
      return (data?.items ?? []) as IssueOut[];
    },
  });
}

export function useEvidenceList(pid: string) {
  return useQuery({
    queryKey: redsKeys.evidence(pid),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/evidence", {
        params: { path: { project_id: pid }, query: { kind: "human_observation" } },
      });
      return (data?.items ?? []) as Evidence[];
    },
  });
}

export function usePrototype(pid: string, ref: Ref | undefined) {
  return useQuery({
    queryKey: ["projects", pid, "objects", ref?.id ?? "", ref?.version ?? 0],
    enabled: !!ref,
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/objects/{obj_id}", {
        params: { path: { project_id: pid, obj_id: ref!.id }, query: { version: ref!.version } },
      });
      return data as unknown as PrototypeVersion;
    },
  });
}

export function useSubmitProposal(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (input: { issueId: string; body: ProposalInput; idempotencyKey: string }) => {
      const { data } = await api.POST("/api/v1/projects/{project_id}/issues/{issue_id}/proposals", {
        params: { path: { project_id: pid, issue_id: input.issueId } },
        body: input.body,
        headers: { "Idempotency-Key": input.idempotencyKey },
      });
      return data as ProposalOut;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: redsKeys.proposals(pid) }),
  });
}

/** PM 核可：帶畫面上看到的版本（proposal_ref）。不是最新版時後端回 409 stale_version。 */
export function useApprove(pid: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (input: { proposal: ProposalOut; idempotencyKey: string }) => {
      const { data } = await api.POST("/api/v1/projects/{project_id}/proposals/{proposal_id}/approval", {
        params: { path: { project_id: pid, proposal_id: input.proposal.id } },
        body: { outcome: "approved", proposal_ref: { id: input.proposal.id, version: input.proposal.version } },
        headers: { "Idempotency-Key": input.idempotencyKey },
      });
      return data as ProposalOut;
    },
    onSettled: (_d, _e, v) => {
      qc.invalidateQueries({ queryKey: redsKeys.proposal(pid, v.proposal.id) });
      qc.invalidateQueries({ queryKey: redsKeys.proposals(pid) });
    },
  });
}
