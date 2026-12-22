/** 專案名稱與存取判斷。後端沒有單筆專案端點，從清單取；不在清單＝他案或不存在。
 *  查詢鍵與 project 模組相同（["projects"]），共用快取。 */
import { useQuery } from "@tanstack/react-query";
import { api } from "../api/client";
import type { Project } from "../api/manual";

export function useProjectName(projectId: string) {
  const q = useQuery({
    queryKey: ["projects"],
    queryFn: async () => {
      const { data } = await api.GET("/api/v1/projects");
      return ((data as { items?: Project[] } | undefined)?.items ?? []) as Project[];
    },
  });
  const project = q.data?.find((p) => p.id === projectId);
  return { name: project?.name ?? "", project, missing: !q.isLoading && !q.error && !project, isLoading: q.isLoading };
}
