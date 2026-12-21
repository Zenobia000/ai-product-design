import type { RouteObject } from "react-router-dom";
import { S5PlanFormPage } from "./pages/S5PlanFormPage";
import { S6PlanViewPage } from "./pages/S6PlanViewPage";

// TODO(T39)：「路徑不符就導回」（12 號文件 §2）要等 1→100 種子專案（專案丙）就緒後再加；
// 目前種子裡同專案成員都在的只有 0→1 的專案甲，PLAN-1 示範暫時用它（PM 同意，2026-12-21）。
export const planRoutes: RouteObject[] = [
  { path: "projects/:pid/plan", element: <S5PlanFormPage /> },
  { path: "projects/:pid/plan/view", element: <S6PlanViewPage /> },
];
