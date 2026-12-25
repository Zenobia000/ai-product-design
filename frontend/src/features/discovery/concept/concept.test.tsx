import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../../test/renderApp";

describe("剛要求的功能要重選範圍", () => {
  it("標出來並先勾好；取消後不會自己勾回來", async () => {
    renderApp("/projects/demo-asked/discovery/concept");
    const asked = await screen.findByRole("checkbox", { name: /匯出報表.*（你剛要求的）/ });
    expect(asked).toBeChecked();
    expect(screen.getByRole("checkbox", { name: /拍照記帳/ })).not.toBeChecked();
    expect(screen.getByText("要保留的功能也要勾")).toBeInTheDocument();
    await userEvent.click(asked);
    await userEvent.click(screen.getByRole("checkbox", { name: /拍照記帳/ }));
    expect(asked).not.toBeChecked();
  });

  it("沒有新要求時照舊：什麼都不先勾", async () => {
    renderApp("/projects/demo-concept/discovery/concept");
    expect(await screen.findByRole("checkbox", { name: /拍照記帳/ })).not.toBeChecked();
    expect(screen.queryByText("要保留的功能也要勾")).not.toBeInTheDocument();
  });
});
