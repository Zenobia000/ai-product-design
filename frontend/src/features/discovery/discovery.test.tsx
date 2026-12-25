import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { renderApp } from "../../test/renderApp";
import { server } from "../../test/server";

describe("P04 反問", () => {
  it("一次一題，略過的題送 __skip__，複選送陣列", async () => {
    let body: unknown;
    server.use(http.post("/api/projects/:pid/messages", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({}, { status: 202 });
    }));
    renderApp("/projects/demo-discovery/discovery/intake");
    await userEvent.click(await screen.findByRole("button", { name: "略過" }));
    await userEvent.click(screen.getByRole("checkbox", { name: "看不懂花費" }));
    await userEvent.click(screen.getByRole("button", { name: "送出" }));
    await waitFor(() => expect(body).toEqual({ content: "最想先解決什麼？：看不懂花費", answers: { q1: "__skip__", q2: ["看不懂花費"] } }));
  });
});

describe("P05 痛點", () => {
  it("預設不勾，沒勾不能送出，勾了送出選項", async () => {
    let body: unknown;
    server.use(http.post("/api/projects/:pid/checkpoints/:cid/decision", async ({ request }) => {
      body = await request.json();
      return HttpResponse.json({}, { status: 202 });
    }));
    renderApp("/projects/demo-pains/discovery/pains");
    const submit = await screen.findByRole("button", { name: "採納痛點" });
    expect(submit).toBeDisabled();
    await userEvent.click(screen.getByRole("checkbox", { name: "記錄太花時間" }));
    await userEvent.click(screen.getByRole("button", { name: "採納 1 個痛點" }));
    await waitFor(() => expect(body).toEqual({ option_ids: ["pain-1"] }));
  });
});
