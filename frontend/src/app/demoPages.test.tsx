/** 每個內建示範專案的每一頁都打開一次：假資料缺欄位時，型別檢查看不到的地方在這裡會現形。 */
import { screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { mockProjects } from "../mocks/handlers";
import { renderApp } from "../test/renderApp";
import { routes } from "./routes";

// 清單從路由表產生，新增頁面不用改這裡
const PATHS = routes[0]!.children!.map((r) => r.path!).filter((p) => p.startsWith("/projects/:pid"));
const DISCOVERY_ONLY = ["demo-concept", "demo-heard", "demo-style", "demo-prototype", "demo-debate", "demo-gap", "demo-evidence", "demo-evidence-raw"];
const IDS = [...mockProjects.map((p) => p.id), ...DISCOVERY_ONLY];

test.each(IDS)("%s 的每一頁都打得開", { timeout: 60_000 }, async (pid) => {
  const broken: string[] = [];
  for (const pattern of ["/projects/:pid", ...PATHS]) {
    const path = pattern.replace(":pid", pid).replace(":rid", "run_demo-completed").replace(":v", "2");
    const view = renderApp(path);
    await waitFor(() => {
      expect(screen.getByRole("heading", { level: 1 })).toBeInTheDocument();
      expect(screen.queryAllByRole("status").filter((el) => el.textContent?.includes("讀取中"))).toHaveLength(0);
    });
    if (screen.queryByRole("heading", { name: "這一頁出錯了" })) broken.push(path);
    view.unmount();
  }
  expect(broken).toEqual([]);
});
