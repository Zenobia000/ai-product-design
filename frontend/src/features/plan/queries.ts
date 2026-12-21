/** plan 模組的查詢（PLAN 草案 §3；本模組唯一呼叫 api client 的地方）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api/client";
import type { PrototypeVersion, Ref, TestPlan, TestPlanInput, TestPlanSummary } from "../../api/manual";

export const planKeys = {
  list: (pid: string) => ["projects", pid, "test-plans"] as const,
  one: (pid: string, planId: string) => ["projects", pid, "test-plans", planId] as const,
  object: (pid: string, id: string, v: number) => ["projects", pid, "objects", id, v] as const,
};

export function usePlanList(projectId: string) {
  return useQuery({
    queryKey: planKeys.list(projectId),
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/test-plans", {
        params: { path: { project_id: projectId } },
      });
      return (data?.items ?? []) as TestPlanSummary[];
    },
  });
}

export function usePlan(projectId: string, planId: string | undefined) {
  return useQuery({
    queryKey: planKeys.one(projectId, planId ?? ""),
    enabled: !!planId,
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/test-plans/{plan_id}", {
        params: { path: { project_id: projectId, plan_id: planId! } },
      });
      return data as TestPlan;
    },
  });
}

/** 原型版本（CORE 物件）。用來在 S6 把引用顯示成名稱與連結。 */
export function usePrototypeVersion(projectId: string, ref: Ref | null | undefined) {
  return useQuery({
    queryKey: planKeys.object(projectId, ref?.id ?? "", ref?.version ?? 0),
    enabled: !!ref,
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects/{project_id}/objects/{obj_id}", {
        params: { path: { project_id: projectId, obj_id: ref!.id }, query: { version: ref!.version } },
      });
      return data as unknown as PrototypeVersion;
    },
  });
}

export interface SavePlanInput {
  plan: Omit<TestPlanInput, "prototype_version_ref">;
  /** 兩欄都有值才登錄原型版本；兩欄都空＝原型版本缺漏 */
  prototype: { label: string; url: string } | null;
  /** 已在前一次嘗試登錄成功的原型版本（重試時不重複登錄） */
  prototypeRef: Ref | null;
  planKey: string;
  prototypeKey: string;
}

/** 儲存＝(1) 必要時先在 CORE 登錄原型版本 (2) 建立計畫 v1。兩步各帶自己的冪等鍵。
 *  暫行做法：CORE 尚無原型版本列表端點，表單無法做下拉選單（PM 同意，2026-12-21）。 */
export function useSavePlan(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (input: SavePlanInput): Promise<{ plan: TestPlan; prototypeRef: Ref | null }> => {
      let ref = input.prototypeRef;
      if (!ref && input.prototype) {
        const { data } = await api.POST("/api/v1/projects/{project_id}/objects", {
          params: { path: { project_id: projectId } },
          body: { kind: "prototype_version", fields: { label: input.prototype.label, url: input.prototype.url } },
          headers: { "Idempotency-Key": input.prototypeKey },
        });
        const obj = (data as unknown as { object: PrototypeVersion }).object;
        ref = { id: obj.id, version: obj.version };
      }
      const { data } = await api.POST("/api/v1/projects/{project_id}/test-plans", {
        params: { path: { project_id: projectId } },
        body: { ...input.plan, prototype_version_ref: ref },
        headers: { "Idempotency-Key": input.planKey },
      });
      return { plan: data as TestPlan, prototypeRef: ref };
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: planKeys.list(projectId) }),
  });
}
