import type { RouteObject } from "react-router-dom";
import { RequirePath } from "../../shared/components/RequirePath";
import { S5PlanFormPage } from "./pages/S5PlanFormPage";
import { S6PlanViewPage } from "./pages/S6PlanViewPage";

// 1→100 專屬：開到 0→1 專案時導回（12 號文件 §2）。
export const planRoutes: RouteObject[] = [
  { path: "projects/:pid/plan", element: (
      <RequirePath path="one_to_hundred">
        <S5PlanFormPage />
      </RequirePath>
    ) },
  { path: "projects/:pid/plan/view", element: (
      <RequirePath path="one_to_hundred">
        <S6PlanViewPage />
      </RequirePath>
    ) },
];
