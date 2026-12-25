import type { RouteObject } from "react-router";
import { PlaceholderPage } from "../../app/StatusPages";
import { HomePage } from "./home/HomePage";
import { ProjectsPage } from "./projects/ProjectsPage";

export const startRoutes: RouteObject[] = [
  { path: "/", element: <HomePage /> },
  { path: "/projects", element: <ProjectsPage /> },
  { path: "/projects/:pid", element: <PlaceholderPage title="專案總覽" /> },
];
