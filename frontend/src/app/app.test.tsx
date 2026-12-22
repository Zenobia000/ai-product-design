import { describe, expect, it } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { db } from "../test/server";
import { renderApp } from "../test/renderApp";
import { ACCOUNT_STORAGE_KEY } from "./AccountProvider";

describe("頁首示範帳號與換頁", () => {
  it("帳號清單來自 GET /demo/accounts，旁邊標「示範帳號」", async () => {
    renderApp("/projects");
    const select = await screen.findByRole("combobox", { name: /示範帳號/ });
    await waitFor(() => expect(select.querySelectorAll("option")).toHaveLength(3));
    expect(screen.getByText("示範帳號")).toBeInTheDocument();
  });

  it("切換帳號：寫入 sessionStorage、之後的請求帶新帳號、導回專案清單", async () => {
    const user = userEvent.setup();
    const { router } = renderApp("/projects/project_a/plan/view");
    const select = await screen.findByRole("combobox", { name: /示範帳號/ });
    await waitFor(() => expect(select.querySelectorAll("option")).toHaveLength(3));
    await user.selectOptions(select, "carol");
    expect(sessionStorage.getItem(ACCOUNT_STORAGE_KEY)).toBe("carol");
    await waitFor(() => expect(router.state.location.pathname).toBe("/projects"));
    expect(await screen.findByText("專案乙")).toBeInTheDocument();
    expect(screen.queryByText("專案丙・訂閱流程改版")).not.toBeInTheDocument();
    expect(db.calls.at(-1)?.user).toBe("carol");
  });

  it("換頁後焦點移到該頁 h1，document.title 跟著改", async () => {
    const user = userEvent.setup();
    renderApp("/projects");
    await user.click(await screen.findByRole("link", { name: /測試計畫：專案丙・訂閱流程改版/ }));
    const h1 = await screen.findByRole("heading", { level: 1, name: /1→100 測試計畫：專案丙・訂閱流程改版/ });
    await waitFor(() => expect(h1).toHaveFocus());
    expect(document.title).toContain("InsightDock");
  });

  it("建立專案對話框：開啟時焦點在名稱欄、Esc 關閉並把焦點還給按鈕", async () => {
    const user = userEvent.setup();
    renderApp("/projects");
    const open = await screen.findByRole("button", { name: "建立專案" });
    await user.click(open);
    expect(screen.getByLabelText("專案名稱")).toHaveFocus();
    expect(screen.getByRole("button", { name: "建立" })).toBeDisabled();
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(open).toHaveFocus();
  });

  it("建立 1→100 專案後進入測試計畫表單，請求帶 Idempotency-Key", async () => {
    const user = userEvent.setup();
    renderApp("/projects");
    await user.click(await screen.findByRole("button", { name: "建立專案" }));
    await user.type(screen.getByLabelText("專案名稱"), "訂閱流程改版");
    await user.click(screen.getByLabelText(/已有原型/));
    await user.click(screen.getByRole("button", { name: "建立" }));
    expect(await screen.findByRole("heading", { level: 1, name: /訂閱流程改版/ })).toBeInTheDocument();
    const post = db.calls.find((c) => c.method === "POST" && c.path === "/api/v1/projects");
    expect(post?.key).toBeTruthy();
    expect(post?.body).toEqual({ name: "訂閱流程改版", path: "one_to_hundred" });
  });
});
