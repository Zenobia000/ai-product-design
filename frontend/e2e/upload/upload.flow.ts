/** 上傳流程：畫面送出、後端檢查與版本紀錄都是真的；人設與計畫頁之後的內容仍是後端假資料。 */
import { expect, test, type Page } from "@playwright/test";
import { zip } from "./zip";

// 後端可能沿用上次的資料（外部容器），專案名稱每次都不同。
const RUN = Date.now().toString(36);
const HTML = "<!doctype html><title>範例</title><h1>座位預約</h1>";
const html = { name: "site.html", mimeType: "text/html", buffer: Buffer.from(HTML) };
const archive = (name: string, files: Record<string, string>) => ({ name, mimeType: "application/zip", buffer: zip(files) });

async function fill(page: Page, file: { name: string; mimeType: string; buffer: Buffer }, project: string, cloud = /可以送到雲端 AI/) {
  await page.goto("/upload");
  await page.getByLabel("選擇檔案").setInputFiles(file);
  await page.getByLabel(/這個產品是做什麼的/).fill("查借閱紀錄");
  await page.getByLabel("專案名稱").fill(`${project} ${RUN}`);
  await page.getByRole("radio", { name: cloud }).check();
}
const submit = (page: Page) => page.getByRole("button", { name: "建立測試計畫" });
const titles = async (page: Page) => ((await (await page.request.get("/api/projects")).json()) as { title: string }[]).map((p) => p.title);

for (const [label, file] of [["HTML", html], ["zip", archive("site.zip", { "index.html": HTML, "css/a.css": "h1{}" })]] as const) {
  test(`${label}：建立專案、到人設頁、記下第 1 版`, async ({ page }) => {
    await fill(page, file, `上傳 ${label}`);
    await submit(page).click();
    await expect(page).toHaveURL(/\/projects\/[^/]+\/testing\/personas$/);
    const pid = page.url().split("/").at(-3)!;
    const versions = await (await page.request.get(`/api/projects/${pid}/versions`)).json();
    expect(versions).toMatchObject([{ version: 1, source: "upload" }]);
    expect(await titles(page)).toContain(`上傳 ${label} ${RUN}`);
  });
}

for (const [label, files, reason] of [
  // 沒有 index.html 但只有一個 HTML 時後端會直接採用，所以要放兩個才算缺首頁。
  ["zip 缺首頁", { "about.html": HTML, "contact.html": HTML }, /首頁|index\.html/],
  ["zip 路徑不安全", { "index.html": HTML, "../outside.html": HTML }, /路徑/],
] as const) {
  test(`${label}：顯示原因、留在本頁、不建立專案`, async ({ page }) => {
    await fill(page, archive("bad.zip", files), label);
    await submit(page).click();
    await expect(page.getByRole("alert")).toContainText(reason);
    await expect(page).toHaveURL(/\/upload$/);
    expect(await titles(page)).not.toContain(`${label} ${RUN}`);
  });
}

test("未勾可以外送：畫面不能送出，直接打 API 後端也拒絕", async ({ page }) => {
  await fill(page, html, "不外送", /含機敏資料/);
  await expect(submit(page)).toBeDisabled();
  const response = await page.request.post("/api/projects/upload", {
    headers: { origin: new URL(page.url()).origin },
    data: { name: `不外送 ${RUN}`, description: "x", external_ok: false, file: { name: "site.html", data: Buffer.from(HTML).toString("base64") } },
  });
  expect((await response.json()).detail.code).toBe("external_not_allowed");
  expect(await titles(page)).not.toContain(`不外送 ${RUN}`);
});

test("上傳新版：版本變成 2", async ({ page }) => {
  await fill(page, html, "上傳新版");
  await submit(page).click();
  await expect(page).toHaveURL(/testing\/personas$/);
  const pid = page.url().split("/").at(-3)!;
  // 「上傳新版」只在 AI 不能直接改時出現；後端還沒判斷這件事，用它的假資料開關叫出那個狀態。
  await page.route("**/iteration/proposals*", (route) => route.continue({ url: `${route.request().url().split("?")[0]}?_stub=not_editable` }));
  await page.goto(`/projects/${pid}/iteration/proposals`);
  await page.getByRole("button", { name: /上傳新版/ }).click();
  const dialog = page.getByRole("dialog");
  await dialog.locator('input[type="file"]').setInputFiles({ ...html, buffer: Buffer.from(`${HTML}<p>v2</p>`) });
  await dialog.getByRole("radio", { name: /可以送到雲端 AI/ }).check();
  await dialog.getByRole("button", { name: "上傳", exact: true }).click();
  await expect(dialog).toBeHidden();
  const versions = await (await page.request.get(`/api/projects/${pid}/versions`)).json();
  expect((versions as { version: number }[]).map((v) => v.version).sort()).toEqual([1, 2]);
});
