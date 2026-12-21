/** 測試用：以真實路由表在記憶體路由中渲染整個 app。 */
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import { RouterProvider, createMemoryRouter } from "react-router-dom";
import { setApiAccount, api } from "../api/client";
import { ACCOUNT_STORAGE_KEY } from "../app/AccountProvider";
import { routes } from "../app/routes";

export function renderApp(path: string, account = "alice") {
  sessionStorage.setItem(ACCOUNT_STORAGE_KEY, account);
  setApiAccount(account);
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } });
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  const utils = render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
  return { ...utils, router, queryClient };
}

export { api };
