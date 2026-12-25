import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { BudgetPausedCard, Button, DecisionCard, Dialog } from "./index";

describe("Dialog", () => {
  function Harness({ dirty = false }: { dirty?: boolean }) {
    const [open, setOpen] = useState(false);
    return (
      <>
        <Button onClick={() => setOpen(true)}>開啟</Button>
        {open && <Dialog title="標題" dirty={dirty} onClose={() => setOpen(false)}><input aria-label="欄位" /></Dialog>}
      </>
    );
  }
  it("焦點進第一個欄位，Esc 關閉後回到原按鈕", async () => {
    render(<Harness />);
    await userEvent.click(screen.getByRole("button", { name: "開啟" }));
    expect(screen.getByRole("textbox", { name: "欄位" })).toHaveFocus();
    await userEvent.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "開啟" })).toHaveFocus();
  });
  it("有未儲存內容時先問要不要放棄", async () => {
    render(<Harness dirty />);
    await userEvent.click(screen.getByRole("button", { name: "開啟" }));
    await userEvent.keyboard("{Escape}");
    expect(screen.getByRole("alert")).toHaveTextContent("要放棄修改嗎？");
  });
});

describe("DecisionCard", () => {
  it("停用原因寫在按鈕旁並連到按鈕", () => {
    render(<DecisionCard kind="decide" title="用這份計畫？" primary={{ label: "確認", onClick: () => {}, blockedReason: "還沒有任務" }} />);
    expect(screen.getByRole("button", { name: "確認" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "確認" })).toHaveAccessibleDescription("還沒有任務");
  });
});

describe("BudgetPausedCard", () => {
  it("新上限要大於已花金額", async () => {
    const onRaise = vi.fn(async () => {});
    render(<BudgetPausedCard scope="project" spentUsd={5} limitUsd={5} onRaise={onRaise} onStay={() => {}} />);
    await userEvent.click(screen.getByRole("button", { name: "調高上限並繼續" }));
    expect(onRaise).not.toHaveBeenCalled();
    expect(screen.getByText("新上限要大於已花金額")).toBeInTheDocument();
  });
});
