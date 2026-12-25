import "@fontsource/noto-sans-tc/500.css";
import "@fontsource/noto-sans-tc/600.css";
import "@fontsource/noto-sans-tc/700.css";
import "@fontsource/noto-sans-tc/800.css";
import "@fontsource/manrope/700.css";
import "@fontsource/manrope/800.css";
import "./shared/tokens/tokens.css";
import "./shared/tokens/base.css";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";
import { routes } from "./app/routes";
import { fitScreen } from "./shared/ui/fitScreen";

async function start() {
  // 後端接好前用 VITE_API_MOCK=1 npm run dev。
  if (import.meta.env.DEV && import.meta.env.VITE_API_MOCK === "1") {
    const { worker } = await import("./mocks/browser");
    await worker.start({ onUnhandledRequest: "bypass" });
  }
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  createRoot(document.getElementById("root")!).render(
    <StrictMode>
      <QueryClientProvider client={client}>
        <RouterProvider router={createBrowserRouter(routes)} />
      </QueryClientProvider>
    </StrictMode>,
  );
}

fitScreen();
void start();
