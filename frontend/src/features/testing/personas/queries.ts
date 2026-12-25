/** P13 的查詢與寫入。寫入回傳整份文件，直接放進快取；之後的變動靠 testing_updated 事件重讀。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post, put } from "../../../shared/api/client";
import { projectKey } from "../../../shared/api/queries";
import type { Schemas } from "../../../shared/api/types";

export type PersonaSet = Schemas["PersonaSet"];
export type TestPlan = Schemas["TestPlan"];
export type Persona = Schemas["TestPersona"];
export type Task = Schemas["TestTask"];
export type Flow = Schemas["Flow"];
export type Kind = "personas" | "plan";

export function useTesting(pid: string) {
  const client = useQueryClient();
  const base = `/projects/${pid}`;
  const key = (name: string) => [...projectKey(pid), name];
  const personas = useQuery({ queryKey: key("personas"), queryFn: () => api<PersonaSet>(`${base}/testing/personas`) });
  const plan = useQuery({ queryKey: key("plan"), queryFn: () => api<TestPlan>(`${base}/testing/plan`) });
  const flow = useQuery({ queryKey: key("flow"), queryFn: () => api<Flow>(`${base}/flow`) });
  // 回來調整再測時，裝置預設沿用上一輪
  const runs = useQuery({ queryKey: key("runs"), queryFn: () => api<Schemas["Run"][]>(`${base}/testing/runs`) });
  const keep = (kind: Kind) => (doc: PersonaSet | TestPlan) => client.setQueryData(key(kind), doc);

  const generate = useMutation({
    mutationFn: ({ kind, note }: { kind: Kind; note?: string }) =>
      post<PersonaSet | TestPlan>(`${base}/testing/${kind}/generate`, note ? { note } : undefined),
    onSuccess: (doc, { kind }) => keep(kind)(doc),
  });
  const savePersonas = useMutation({
    mutationFn: (list: Persona[]) => put<PersonaSet>(`${base}/testing/personas`, { base_version: personas.data?.version ?? 0, personas: list }),
    onSuccess: keep("personas"),
  });
  const savePlan = useMutation({
    mutationFn: (tasks: Task[]) => put<TestPlan>(`${base}/testing/plan`, { base_version: plan.data?.version ?? 0, tasks }),
    onSuccess: keep("plan"),
  });
  /** 確認人設；計畫還沒有或是舊版時接著產生。 */
  const confirmPersonas = useMutation({
    mutationFn: async () => {
      const confirmed = await post<PersonaSet>(`${base}/testing/personas/confirm`, { version: personas.data?.version });
      keep("personas")(confirmed);
      if (plan.data?.status === "none") keep("plan")(await post<TestPlan>(`${base}/testing/plan/generate`));
    },
  });
  const startRun = useMutation({
    // 版本在別處變過（例如 409 personas_stale、plan_stale）時重新讀取。
    onError: () => void client.invalidateQueries({ queryKey: projectKey(pid) }),
    mutationFn: async (device: Schemas["RunCreate"]["device"]) => {
      let current = plan.data!;
      if (current.status !== "confirmed" || current.stale) {
        current = await post<TestPlan>(`${base}/testing/plan/confirm`, { version: current.version });
        keep("plan")(current);
      }
      const body: Schemas["RunCreate"] = {
        persona_version: personas.data!.version, plan_version: current.version, device, budget_usd: flow.data!.default_run_budget_usd,
      };
      return post<Schemas["Run"]>(`${base}/testing/runs`, body);
    },
  });
  const raiseBudget = useMutation({
    mutationFn: (limit_usd: number) => post<Schemas["BudgetState"]>(`${base}/budget`, { limit_usd }),
    onSuccess: () => void client.invalidateQueries({ queryKey: projectKey(pid) }),
  });
  const reload = () => {
    for (const m of [savePersonas, savePlan, confirmPersonas, startRun]) m.reset();
    void client.invalidateQueries({ queryKey: projectKey(pid) });
  };
  return { lastDevice: runs.data?.at(-1)?.device, personas, plan, flow, raiseBudget, generate, savePersonas, savePlan, confirmPersonas, startRun, reload };
}
