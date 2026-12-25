import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { server } from "../../test/server";
import { renderApp } from "../../test/renderApp";

const NOTE = "首頁搜尋找不到書時，改列最接近的書";
const done = (id: string) => renderApp(`/projects/${id}/iteration/revisions/2`);

describe("在原型頁直接寫說明的改版", () => {
  it("P18：列出使用者寫的話，不寫 0 項；沒跑過內測時不給必定失敗的選項", async () => {
    done("demo-direct");
    expect(await screen.findByRole("heading", { name: "你要求的修改" })).toBeInTheDocument();
    expect(screen.getByText(NOTE)).toBeInTheDocument();
    expect(screen.queryByText(/0 項/)).not.toBeInTheDocument();
    expect(await screen.findByText("還沒跑過內測，先到受測人設頁確認")).toBeInTheDocument();
    expect(screen.getByRole("radio", { name: /開始內測/ })).toBeInTheDocument();
    expect(screen.queryByRole("radio", { name: /再測一輪/ })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("radio", { name: /結案/ }));
    await userEvent.click(screen.getByRole("button", { name: "確認" }));
    expect(within(await screen.findByRole("dialog")).getByText(`要求改：${NOTE}`)).toBeInTheDocument();
  });

  it("P18：沒跑過內測按「再改一次」回原型頁，沒有改法選單", async () => {
    const { router } = done("demo-direct");
    await userEvent.click(await screen.findByRole("radio", { name: /再改一次/ }));
    expect(screen.getByText("回原型頁寫下要改什麼")).toBeInTheDocument();
    expect(screen.queryByLabelText("怎麼改")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "確認" }));
    expect(router.state.location.pathname).toBe("/projects/demo-direct/discovery/prototype");
  });

  it("P18：有沒做到的項目時不說全部沒做到，出口是回原型頁", async () => {
    done("demo-direct-notdone");
    expect(await screen.findByRole("heading", { level: 1, name: "改版完成，部分沒做到：v2" })).toBeInTheDocument();
    expect(await screen.findByRole("link", { name: "回原型頁再寫一次" })).toHaveAttribute("href", "/projects/demo-direct-notdone/discovery/prototype");
    expect(screen.queryByRole("button", { name: "加註意見再改" })).not.toBeInTheDocument();
  });

  it("P17 沒改到：只給回原型頁", async () => {
    renderApp("/projects/demo-direct-nochange/iteration/revising");
    expect(await screen.findByRole("heading", { name: "你要求的修改（沒有改到）" })).toBeInTheDocument();
    expect(screen.getByText("照你寫的說明・從 v1 改起")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "回原型頁再寫一次" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "加註意見再改" })).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "換另一案" })).not.toBeInTheDocument();
  });

  it("P17 失敗：再試一次走專案重試，不送到沒有的方案", async () => {
    const calls: string[] = [];
    server.use(http.post("/api/projects/:pid/*", ({ request }) => { calls.push(new URL(request.url).pathname); return HttpResponse.json({}, { status: 202 }); }));
    renderApp("/projects/demo-direct-failed/iteration/revising");
    await userEvent.click(await screen.findByRole("button", { name: "再試一次" }));
    await waitFor(() => expect(calls).toEqual(["/api/projects/demo-direct-failed/retry"]));
    expect(screen.queryByRole("link", { name: "回方案比較" })).not.toBeInTheDocument();
  });
});
