import { render, screen } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it, vi } from "vitest";
import { RouteErrorPage } from "./StatusPages";

const Boom = () => { throw new Error("boom"); };

describe("畫面出錯", () => {
  it("給中文說明和兩個出口", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    vi.spyOn(console, "warn").mockImplementation(() => {});
    render(<RouterProvider router={createMemoryRouter([{ errorElement: <RouteErrorPage />, children: [{ path: "/projects/:pid/x", element: <Boom /> }] }], { initialEntries: ["/projects/p1/x"] })} />);
    expect(await screen.findByRole("heading", { name: "這一頁出錯了" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "重新載入" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "回專案總覽" })).toHaveAttribute("href", "/projects/p1");
    expect(console.error).toHaveBeenCalled(); // 錯誤頁不能把錯誤吞掉
    vi.restoreAllMocks();
  });
});
