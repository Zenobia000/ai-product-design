/** project 模組的查詢（本模組唯一呼叫 api client 的地方）。 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../../api/client";
import type { Project, ProjectPath } from "../../api/manual";

export const projectKeys = {
  all: ["projects"] as const,
};

export function useProjects() {
  return useQuery({
    queryKey: projectKeys.all,
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects");
      return ((data as { items?: Project[] } | undefined)?.items ?? []) as Project[];
    },
  });
}

/** 單一專案：後端沒有單筆端點，從清單取。不在清單裡＝他案或不存在。 */
export function useProject(projectId: string) {
  const q = useProjects();
  return { ...q, project: q.data?.find((p) => p.id === projectId) };
}

export function useCreateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (input: { name: string; path: ProjectPath; idempotencyKey: string }) => {
      const { data } = await api.POST("/api/v1/projects", {
        body: { name: input.name, path: input.path },
        headers: { "Idempotency-Key": input.idempotencyKey },
      });
      return (data as unknown as { project: Project }).project;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: projectKeys.all }),
  });
}
