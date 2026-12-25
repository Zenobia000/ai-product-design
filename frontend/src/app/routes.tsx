/** 路由只在這裡組合；每條線只改自己 features/<線>/routes.tsx。 */
import type { RouteObject } from "react-router";
import { discoveryRoutes } from "../features/discovery/routes";
import { iterationRoutes } from "../features/iteration/routes";
import { startRoutes } from "../features/start/routes";
import { testingRoutes } from "../features/testing/routes";
import { ComingSoonPage, NotFoundPage } from "./StatusPages";

export const routes: RouteObject[] = [
  ...startRoutes,
  ...discoveryRoutes,
  ...testingRoutes,
  ...iterationRoutes,
  { path: "/projects/:pid/verification", element: <ComingSoonPage /> },
  { path: "/projects/:pid/decisions", element: <ComingSoonPage /> },
  { path: "*", element: <NotFoundPage /> },
];
