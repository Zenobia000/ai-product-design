import { useQuery } from "@tanstack/react-query";
import { api } from "./client";
import type { Flow, ProjectSummary } from "./types";

/** 專案內的查詢一律以這個開頭，收到 SSE 事件時會一起重讀。 */
export const projectKey = (pid: string) => ["project", pid] as const;

export const useProjects = () => useQuery({ queryKey: ["projects"], queryFn: () => api<ProjectSummary[]>("/projects") });
export const useProject = (pid: string | undefined) =>
  useQuery({ queryKey: projectKey(pid ?? ""), queryFn: () => api<ProjectSummary>(`/projects/${pid}`), enabled: Boolean(pid) });
export const useFlow = (pid: string | undefined) =>
  useQuery({ queryKey: [...projectKey(pid ?? ""), "flow"], queryFn: () => api<Flow>(`/projects/${pid}/flow`), enabled: Boolean(pid) });
