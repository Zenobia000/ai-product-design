import type { RouteObject } from "react-router";
import { HomePage } from "./home/HomePage";
import { OverviewPage } from "./overview/OverviewPage";
import { ProjectsPage } from "./projects/ProjectsPage";

export const startRoutes: RouteObject[] = [
  { path: "/", element: <HomePage /> },
  { path: "/projects", element: <ProjectsPage /> },
  { path: "/projects/:pid", element: <OverviewPage /> },
];
