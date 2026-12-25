/** 線 B（工程開發2）擁有 features/testing：換掉佔位頁即可。 */
import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";
import { PersonasPage } from "./personas/PersonasPage";
import { RunPage } from "./run/RunPage";
import { UploadPage } from "./upload/UploadPage";

export const testingRoutes: RouteObject[] = [
  { path: "/upload", element: <UploadPage /> },
  { path: "/projects/:pid/testing/personas", element: <PersonasPage /> },
  { path: "/projects/:pid/testing/runs/:rid", element: <RunPage /> },
  { path: "/projects/:pid/testing/runs/:rid/report", element: <PlaceholderPage key="report" title="內測報告" /> },
];
