/** 線 B（工程開發2）擁有 features/iteration：換掉佔位頁即可。 */
import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";

export const iterationRoutes: RouteObject[] = [
  { path: "/projects/:pid/iteration/proposals", element: <PlaceholderPage key="proposals" title="改版方案比較" /> },
  { path: "/projects/:pid/iteration/revising", element: <PlaceholderPage key="revising" title="AI 修改介面中" /> },
  { path: "/projects/:pid/iteration/revisions/:v", element: <PlaceholderPage key="done" title="改版完成" /> },
  { path: "/projects/:pid/iteration/closing-prd", element: <PlaceholderPage key="prd" title="結案 PRD 與上線成效" /> },
];
