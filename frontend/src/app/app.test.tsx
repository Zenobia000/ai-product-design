import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { mockProjects } from "../mocks/handlers";
import { renderApp } from "../test/renderApp";
import { buildNav, buildStages } from "./nav";

const [discovery, upload, iteration] = ["demo-discovery", "demo-upload", "demo-iteration"].map((id) => mockProjects.find((p) => p.id === id));

describe("左欄與階段列", () => {
  it("上傳專案的前三站是沒有這一步，不打勾", () => {
    expect(buildStages(upload!).map((s) => s.state)).toEqual(["skipped", "skipped", "skipped", "current", "idle"]);
  });
  it("0→1 只開放走到的步驟；測試驗證與決策紀錄停用", () => {
    const state = Object.fromEntries(buildNav(discovery!).map((i) => [i.id, i.state]));
    expect(state).toMatchObject({ requirements: "open", research: "locked", verification: "soon", decisions: "soon", delivery: "locked" });
  });
  it("有內測結果後，設計方案連到改版", () => {
    expect(buildNav(iteration!).find((i) => i.id === "design")?.to).toBe("/projects/demo-iteration/iteration/proposals");
  });
});

describe("路由", () => {
  it("全部專案：等你決定的排最前面", async () => {
    renderApp("/projects");
    const items = await screen.findAllByRole("listitem");
    expect(within(items[0]!).getByRole("link", { name: "範例專案甲" })).toBeInTheDocument();
  });
  it("專案頁有外殼與標題", async () => {
    renderApp("/projects/demo-upload/testing/personas");
    expect(await screen.findByRole("heading", { level: 1, name: "受測人設與測試計畫" })).toBeInTheDocument();
    expect(await screen.findByText("範例專案乙")).toBeInTheDocument();
  });
  it("找不到的專案顯示共用頁", async () => {
    renderApp("/projects/none");
    expect(await screen.findByRole("heading", { name: "找不到這一頁" })).toBeInTheDocument();
  });
  it("停用的舊網址顯示尚未開放", () => {
    renderApp("/projects/demo-upload/decisions");
    expect(screen.getByRole("heading", { name: "這個功能尚未開放" })).toBeInTheDocument();
  });
});

describe("左欄目前項目與改版頁", () => {
  const [, upload, iteration] = ["demo-discovery", "demo-upload", "demo-iteration"].map((id) => mockProjects.find((p) => p.id === id)!);
  const current = (path: string) => buildNav(iteration!, undefined, path).filter((i) => i.current).map((i) => i.id);
  it("子頁標在所屬項目", () => {
    const base = "/projects/demo-iteration";
    expect(current(`${base}/testing/runs/r1/report`)).toEqual(["prototype"]);
    expect(current(`${base}/iteration/revisions/2`)).toEqual(["design"]);
    expect(current(`${base}/discovery/debate`)).toEqual(["research"]);
    expect(current(base)).toEqual(["overview"]);
  });
  it("上傳專案在 /flow 可產生方案時解鎖設計方案", () => {
    const design = buildNav(upload!, { actions: ["propose"] } as never).find((i) => i.id === "design");
    expect(design?.state).toBe("open");
  });
  it("改版頁階段列亮設計", () => {
    const stages = buildStages(iteration!, "/projects/demo-iteration/iteration/proposals");
    expect(stages.find((s) => s.id === "design")?.state).toBe("current");
    expect(stages.find((s) => s.id === "develop")?.state).toBe("done");
  });
});

describe("窄螢幕左欄", () => {
  it("打開後換頁會收起", async () => {
    vi.stubGlobal("matchMedia", () => ({ matches: false }));
    try {
      renderApp("/projects/demo-discovery");
      const toggle = await screen.findByRole("button", { name: "專案選單" });
      expect(toggle).toHaveAttribute("aria-expanded", "false");
      await userEvent.click(toggle);
      await userEvent.click(await screen.findByRole("link", { name: /產品需求/ }));
      await screen.findByRole("heading", { level: 1, name: "反問補齊需求" });
      expect(screen.getByRole("button", { name: "專案選單" })).toHaveAttribute("aria-expanded", "false");
    } finally {
      vi.unstubAllGlobals();
    }
  });
});
