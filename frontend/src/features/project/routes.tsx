import type { RouteObject } from "react-router-dom";
import { S1ProjectListPage } from "./pages/S1ProjectListPage";

export const projectRoutes: RouteObject[] = [{ path: "projects", element: <S1ProjectListPage /> }];
