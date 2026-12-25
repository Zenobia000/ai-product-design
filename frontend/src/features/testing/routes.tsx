/** 線 B（工程開發2）擁有 features/testing：換掉佔位頁即可。 */
import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";
import { UploadPage } from "./upload/UploadPage";

export const testingRoutes: RouteObject[] = [
  { path: "/upload", element: <UploadPage /> },
  { path: "/projects/:pid/testing/personas", element: <PlaceholderPage key="personas" title="受測人設與測試計畫" /> },
  { path: "/projects/:pid/testing/runs/:rid", element: <PlaceholderPage key="run" title="內測執行中" /> },
  { path: "/projects/:pid/testing/runs/:rid/report", element: <PlaceholderPage key="report" title="內測報告" /> },
];
