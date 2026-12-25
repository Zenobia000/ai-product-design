import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { expect, test } from "vitest";
import { renderApp } from "../../../test/renderApp";
import { server } from "../../../test/server";

const submit = () => screen.getByRole("button", { name: "建立測試計畫" });
const page = new File(["<html></html>"], "index.html", { type: "text/html" });

async function fill(user: ReturnType<typeof userEvent.setup>, cloud = "可以送到雲端 AI") {
  await user.upload(screen.getByLabelText("選擇檔案"), page);
  await user.type(screen.getByLabelText(/這個產品是做什麼的/), "查借閱紀錄");
  await user.type(screen.getByLabelText("專案名稱"), "範例");
  await user.click(screen.getByRole("radio", { name: new RegExp(cloud) }));
}

test("外送沒有預設值；缺什麼就寫什麼", () => {
  renderApp("/upload");
  for (const radio of screen.getAllByRole("radio")) expect(radio).not.toBeChecked();
  expect(submit()).toBeDisabled();
  expect(submit()).toHaveAccessibleDescription("還缺：產品介面、產品描述、專案名稱、資料能否外送");
});

test("含機敏資料或不確定時不能送出，並說明原因", async () => {
  const user = userEvent.setup();
  renderApp("/upload");
  await fill(user, "含機敏資料");
  expect(submit()).toBeDisabled();
  expect(submit()).toHaveAccessibleDescription("這一版沒有接地端模型，含機敏資料的介面還不能測");
});

test("送出 base64 內容後到人設與計畫頁", async () => {
  let body: unknown;
  server.use(http.post("/api/projects/upload", async ({ request }) => {
    body = await request.json();
    return HttpResponse.json({ id: "demo-upload" }, { status: 201 });
  }));
  const user = userEvent.setup();
  const { router } = renderApp("/upload");
  await fill(user);
  await user.click(submit());
  await waitFor(() => expect(router.state.location.pathname).toBe("/projects/demo-upload/testing/personas"));
  expect(body).toEqual({ name: "範例", description: "查借閱紀錄", external_ok: true, file: { name: "index.html", data: btoa("<html></html>") } });
});

test("後端拒絕時顯示原因，已填內容保留", async () => {
  server.use(http.post("/api/projects/upload", () =>
    HttpResponse.json({ detail: { code: "no_entry", message: "壓縮檔裡找不到首頁 HTML" } }, { status: 422 })));
  const user = userEvent.setup();
  renderApp("/upload");
  await fill(user);
  await user.click(submit());
  expect(await screen.findByRole("alert")).toHaveTextContent("壓縮檔裡找不到首頁 HTML");
  expect(screen.getByLabelText(/這個產品是做什麼的/)).toHaveValue("查借閱紀錄");
});

test("格式不對的檔案指出是哪一個", async () => {
  const user = userEvent.setup({ applyAccept: false });
  renderApp("/upload");
  await user.upload(screen.getByLabelText("選擇檔案"), new File(["x"], "notes.txt"));
  expect(screen.getByRole("alert")).toHaveTextContent("「notes.txt」格式不對");
});

test("超過後端給的大小上限就擋下", async () => {
  server.use(http.get("/api/upload-limits", () => HttpResponse.json({ max_bytes: 5, extensions: [".html", ".zip"] })));
  const user = userEvent.setup();
  renderApp("/upload");
  await screen.findByText(/大小上限/);
  await fill(user);
  expect(screen.getByRole("alert")).toHaveTextContent("「index.html」超過大小上限");
  expect(submit()).toBeDisabled();
});

test("上傳忙碌時寫出下一步", async () => {
  server.use(http.post("/api/projects/upload", () => HttpResponse.json({ detail: { code: "upload_busy", message: "busy" } }, { status: 429 })));
  const user = userEvent.setup();
  renderApp("/upload");
  await fill(user);
  await user.click(submit());
  expect(await screen.findByRole("alert")).toHaveTextContent("現在有其他檔案正在處理，請稍後再按一次。");
});
