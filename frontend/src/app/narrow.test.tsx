import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, test, vi } from "vitest";
import { renderApp } from "../test/renderApp";

const width = (narrow: boolean) => vi.stubGlobal("matchMedia", (query: string) => ({
  matches: query.includes("max-width: 767") ? narrow : !narrow, addEventListener() {}, removeEventListener() {},
}));
afterEach(() => vi.unstubAllGlobals());
const PATH = "/projects/demo-reported/testing/runs/run_demo-completed/report";
const order = () => screen.getByRole("main").compareDocumentPosition(screen.getByRole("complementary", { name: "對話與決定" }));

test("手機寬度：決定卡在內容之後，跳轉連結把焦點移到卡片標題", async () => {
  width(true);
  const user = userEvent.setup();
  renderApp(PATH);
  const link = await screen.findByRole("link", { name: "等你決定：接下來要做什麼？" });
  expect(order() & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  await user.click(link);
  expect(screen.getByRole("heading", { name: "接下來要做什麼？" })).toHaveFocus();
});

test("寬螢幕沒有跳轉連結", async () => {
  width(false);
  renderApp(PATH);
  await screen.findByRole("button", { name: "依這份報告改介面" });
  await waitFor(() => expect(screen.queryByRole("link", { name: /^等你決定/ })).not.toBeInTheDocument());
});
