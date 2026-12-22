import { describe, expect, it } from "vitest";
import { http, HttpResponse } from "msw";
import { server, db } from "../test/server";
import { api, setApiAccount } from "./client";
import { ApiError } from "./errors";

describe("API client 中介層", () => {
  it("每個請求帶目前帳號的 X-Demo-User", async () => {
    setApiAccount("bob");
    await api.GET("/api/v1/projects");
    expect(db.calls.at(-1)?.user).toBe("bob");
  });

  it("建立物件的 POST 沒帶 Idempotency-Key 時在前端就擋下，不送出請求", async () => {
    setApiAccount("alice");
    const before = db.calls.length;
    await expect(
      api.POST("/api/v1/projects/{project_id}/test-plans", {
        params: { path: { project_id: "project_a" } },
        body: {},
      }),
    ).rejects.toMatchObject({ code: "client_missing_idempotency_key" });
    expect(db.calls.length).toBe(before);
  });

  it("後端錯誤格式轉成 ApiError（含 code 與 param）", async () => {
    server.use(
      http.get("*/api/v1/projects", () =>
        HttpResponse.json(
          { error: { type: "invalid_request_error", code: "validation_failed", message: "格式錯", param: ["name"] } },
          { status: 422 },
        ),
      ),
    );
    const e = await api.GET("/api/v1/projects").catch((x: unknown) => x);
    expect(e).toBeInstanceOf(ApiError);
    expect(e).toMatchObject({ status: 422, code: "validation_failed", param: ["name"], message: "格式錯" });
  });

  it("他案（404 not_found）判定為無權限", async () => {
    setApiAccount("carol");
    const e = await api
      .GET("/api/v1/projects/{project_id}/test-plans", { params: { path: { project_id: "project_a" } } })
      .catch((x: unknown) => x);
    expect((e as ApiError).isNoAccess).toBe(true);
  });

  it("連不上後端時轉成 network_error", async () => {
    server.use(http.get("*/api/v1/projects", () => HttpResponse.error()));
    const e = await api.GET("/api/v1/projects").catch((x: unknown) => x);
    expect(e).toMatchObject({ code: "network_error" });
  });
});
