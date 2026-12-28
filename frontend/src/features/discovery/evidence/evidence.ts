/** 真人證據端點。0→1 不問外送（使用者 2026-12-25）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ApiFailure, api, post } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import type { EvidenceReport, InterviewInfo, InterviewSessionBody } from "../types";

export const useEvidence = (pid: string) =>
  useQuery({
    queryKey: [...projectKey(pid), "evidence"],
    queryFn: () => api<EvidenceReport>(`/projects/${pid}/real-evidence`).catch((e: unknown) => (e instanceof ApiFailure && e.status === 404 ? null : Promise.reject(e))),
    // AI 擷取中每 2 秒重讀
    refetchInterval: (q) => (q.state.data?.extract_status === "running" ? 2000 : false),
  });

export const useInterview = (pid: string, enabled: boolean) =>
  useQuery({ queryKey: [...projectKey(pid), "interview"], queryFn: () => api<InterviewInfo>(`/projects/${pid}/interview`), enabled });

export function useEvidenceActions(pid: string) {
  const client = useQueryClient();
  const options = { onSettled: () => client.invalidateQueries({ queryKey: projectKey(pid) }) };
  const base = `/projects/${pid}`;
  /** 檔案已經存好才會走到這裡：開始擷取失敗不算整個失敗，不然使用者會再送一次，多一份重複的資料。回傳有沒有開始。 */
  const start = () => post(`${base}/real-evidence/extract`).then(() => true, () => false);
  return {
    upload: useMutation({
      mutationFn: async (f: { file: File; consent_scope: string; reviewer: string; respondent_label: string }) => {
        await post(`${base}/real-evidence/files`, {
          name: f.file.name, text: await f.file.text(), consent_scope: f.consent_scope,
          ...(f.reviewer && { reviewer: f.reviewer }), ...(f.respondent_label && { respondent_label: f.respondent_label }),
        });
        return start();
      },
      ...options,
    }),
    extract: useMutation({ mutationFn: () => post(`${base}/real-evidence/extract`), ...options }),
    remove: useMutation({ mutationFn: (id: string) => api(`${base}/real-evidence/files/${id}`, { method: "DELETE" }), ...options }),
    review: useMutation({
      mutationFn: ({ id, status }: { id: string; status: "verified" | "rejected" }) => post(`${base}/real-evidence/testimonies/${id}/review`, { review_status: status }),
      ...options,
    }),
    addSession: useMutation({
      mutationFn: async (body: InterviewSessionBody) => {
        await post(`${base}/interview/sessions`, body);
        return start();
      },
      ...options,
    }),
  };
}
