import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../test/renderApp";

const open = (id: string) => renderApp(`/projects/${id}/iteration/revisions/2`);
const WHY = "同一頁重新產生時沒有帶到，原本的問題可能又出現。";

describe("先前的修正沒有保留", () => {
  it("P18：標題、原文、建議與一個按鈕；結案確認也列出", async () => {
    open("demo-lost");
    expect(await screen.findByRole("heading", { level: 1, name: "改版完成，先前的修正沒有保留：v2" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "產生了 v2，但先前的 1 項修正沒有保留" })).toBeInTheDocument();
    expect(screen.getByText("v1 修過：「首頁找不到「預約座位」的入口」")).toBeInTheDocument();
    expect(await screen.findByText(`${WHY}先在預覽試一次，或再測一輪；問題還在，就再改一次。`)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "加註意見再改" })).toHaveLength(1);
    await userEvent.click(screen.getByRole("radio", { name: /結案/ }));
    await userEvent.click(screen.getByRole("button", { name: "確認" }));
    expect(within(await screen.findByRole("dialog")).getByText("v1 修過的「首頁找不到「預約座位」的入口」可能沒有保留")).toBeInTheDocument();
  });

  it("和沒做到合成一張，沒有原文的另有寫法", async () => {
    open("demo-lost-both");
    expect(await screen.findByRole("heading", { name: "產生了 v2，但有 1 項沒做到，先前的 2 項修正沒有保留" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "改版完成，部分沒做到：v2" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "這次沒做到" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "先前修過、這版沒有保留" })).toBeInTheDocument();
    expect(screen.getByText("v1 的一項修正（沒有留下說明）")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "加註意見再改" })).toHaveLength(1);
  });

  it("已結案不放建議和按鈕", async () => {
    open("demo-lost-closed");
    expect(await screen.findByRole("heading", { name: "產生了 v2，但先前的 2 項修正沒有保留" })).toBeInTheDocument();
    expect(await screen.findByText("專案已結案，重新打開後才能修改")).toBeInTheDocument();
    expect(screen.queryByText(new RegExp(WHY))).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "加註意見再改" })).not.toBeInTheDocument();
  });

  it("沒有這個欄位就不顯示", async () => {
    open("demo-iteration");
    await screen.findByRole("heading", { level: 1, name: "改版完成：v2" });
    expect(screen.queryByText(/沒有保留/)).not.toBeInTheDocument();
  });

  it("P11：同樣的提示放在原型上方，不另放按鈕", async () => {
    renderApp("/projects/demo-lost-trial/discovery/prototype");
    expect(await screen.findByRole("heading", { name: "產生了 v3，但先前的 1 項修正沒有保留" })).toBeInTheDocument();
    expect(screen.getByText("v2 修過：「存檔後沒有任何提示」")).toBeInTheDocument();
    expect(screen.getByText(`${WHY}先在下面的原型試一次；問題還在，可以再改一次。`)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "加註意見再改" })).not.toBeInTheDocument();
  });
});
