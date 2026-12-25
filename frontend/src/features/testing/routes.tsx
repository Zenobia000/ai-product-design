/** 線 B（工程開發2）擁有 features/testing：換掉佔位頁即可。 */
import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";

export const testingRoutes: RouteObject[] = [
  // P12 還沒有專案，不套 ProjectShell
  { path: "/upload", element: <main><h1>上傳產品介面</h1></main> },
  { path: "/projects/:pid/testing/personas", element: <PlaceholderPage key="personas" title="受測人設與測試計畫" /> },
  { path: "/projects/:pid/testing/runs/:rid", element: <PlaceholderPage key="run" title="內測執行中" /> },
  { path: "/projects/:pid/testing/runs/:rid/report", element: <PlaceholderPage key="report" title="內測報告" /> },
];
