import type { RouteObject } from "react-router-dom";
import { T1EvidencePage } from "./pages/T1EvidencePage";
import { T3JudgmentPage } from "./pages/T3JudgmentPage";

export const triaRoutes: RouteObject[] = [
  { path: "projects/:pid/evidence", element: <T1EvidencePage /> },
  { path: "projects/:pid/evidence/issues/:issueId", element: <T3JudgmentPage /> },
];
