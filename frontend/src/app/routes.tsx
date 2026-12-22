/** 路由組合（docs/12_frontend_architecture.md §2）。各功能目錄匯出自己的 route 物件，這裡只組合。
 *  目前功能少，先不 lazy 載入；換頁焦點依賴 h1 在同一次 render 出現（AppShell.useRouteFocus）。 */
import { Navigate, Outlet, type RouteObject } from "react-router-dom";
import { planRoutes } from "../features/plan/routes";
import { projectRoutes } from "../features/project/routes";
import { redsRoutes } from "../features/reds/routes";
import { triaRoutes } from "../features/tria/routes";
import { AccountProvider } from "./AccountProvider";
import { AppShell } from "./AppShell";

function Root() {
  return (
    <AccountProvider>
      <AppShell>
        <Outlet />
      </AppShell>
    </AccountProvider>
  );
}

function NotFoundPage() {
  return (
    <>
      <h1>找不到這個頁面</h1>
      <p>
        <a href="/projects">回到專案清單</a>
      </p>
    </>
  );
}

export const routes: RouteObject[] = [
  {
    path: "/",
    element: <Root />,
    children: [
      { index: true, element: <Navigate to="/projects" replace /> },
      ...projectRoutes,
      ...planRoutes,
      ...triaRoutes,
      ...redsRoutes,
      { path: "*", element: <NotFoundPage /> },
    ],
  },
];
