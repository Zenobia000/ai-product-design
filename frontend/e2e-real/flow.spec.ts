/** 0→1：想法 → 原型 → 修改出新版 → 重做一步。每次都開新專案，可重複跑。 */
import { expect, test, type Page } from "@playwright/test";

const click = (page: Page, name: string | RegExp) => page.getByRole("button", { name }).click();
const h1 = (page: Page, name: string) => expect(page.getByRole("heading", { level: 1, name })).toBeVisible();

/** 照畫面上的「前往下一步」走，像使用者一樣，不直接改網址。 */
async function next(page: Page, step: string) {
  // 驗收要實際截圖，做完原型可能要兩三分鐘
  await page.getByRole("link", { name: /^前往：/ }).click({ timeout: 180_000 });
  await expect(page).toHaveURL(new RegExp(`/discovery/${step}$`));
}

async function intake(page: Page) {
  await page.goto("/");
  await page.getByLabel("你的想法").fill("做一個記帳工具");
  await click(page, "送出");
  await h1(page, "反問補齊需求");
  const confirm = page.getByRole("button", { name: "就照這樣開始" });
  const skip = page.getByRole("button", { name: "略過", exact: true });
  // 一次一題，全部略過；送出後按鈕會忙碌，等到確認卡出現為止
  await expect(async () => {
    if (await skip.isEnabled({ timeout: 1000 }).catch(() => false)) await skip.click({ timeout: 2000 });
    await expect(confirm).toBeVisible({ timeout: 1000 });
  }).toPass({ timeout: 90_000 });
  await confirm.click();
  await next(page, "pains");
  await h1(page, "痛點收集");
}

async function intakeToPains(page: Page) {
  await intake(page);
  await page.getByRole("checkbox").first().check();
  await click(page, /^採納 1 個痛點/);
}

async function debateAndGap(page: Page) {
  await next(page, "debate");
  await click(page, "開啟報告");
  const report = page.getByRole("dialog", { name: "人設辯論結果" });
  await report.getByRole("group", { name: "哪些假設要排進驗證？" }).getByRole("checkbox").first().check();
  await report.getByRole("button", { name: "用問卷驗證假設" }).click();
  await expect(report).toBeHidden();
  await next(page, "gap");
  await h1(page, "競品缺口與專家問卷");
  const download = page.waitForEvent("download");
  await click(page, "下載問卷並往下");
  expect((await download).suggestedFilename()).toBe("questionnaire.md");
}

async function conceptToPrototype(page: Page) {
  await next(page, "concept");
  await h1(page, "產品概念書");
  await page.getByRole("checkbox").first().check();
  await click(page, "開始設計介面");
  await page.getByRole("dialog", { name: "採用這份概念書？" }).getByRole("button", { name: "開始設計介面" }).click();
  await next(page, "style");
  await page.getByRole("radio").first().check();
  await click(page, "做成原型");
  await next(page, "prototype");
  await h1(page, "開發原型");
  await expect(page.getByRole("button", { name: "送去測試" })).toBeVisible({ timeout: 120_000 });
}

const shot = (page: Page, name: string) => page.screenshot({ path: `test-results/real/${name}.png`, fullPage: true });

test("略過真人證據，做出原型，送修改得到新版，再重做一步", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => { if (r.url().includes("/api/") && r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });

  await intakeToPains(page);
  await debateAndGap(page);
  await next(page, "evidence");
  await h1(page, "真人證據");
  await click(page, "略過");
  await conceptToPrototype(page);
  await shot(page, "prototype-first");
  await expect(page.frameLocator("iframe").locator("body")).not.toBeEmpty();
  // 假驗收預設先退一輪，所以第一次做好的不一定是 v1
  const versionLabel = page.getByText(/^原型 v\d+$/);
  const versionOf = async () => Number((await versionLabel.textContent())!.replace(/\D/g, ""));
  const first = await versionOf();

  // 送修改：假模型把它當新功能，回到選功能範圍，再走到新版
  await click(page, "需要修改");
  await page.getByLabel("要改什麼？").fill("首頁的按鈕放大一點");
  await click(page, "送出修改");
  await conceptToPrototype(page);
  await expect.poll(versionOf).toBeGreaterThan(first);
  await shot(page, "prototype-revised");

  // 重做「設計方案」：已決定過的頁從左欄進
  await page.getByRole("navigation", { name: "專案" }).getByRole("link", { name: /設計方案/ }).click();
  await click(page, "重做這一步");
  await page.getByRole("dialog").getByRole("button", { name: /重做|重新/ }).click();
  await expect(page.getByRole("radio").first()).toBeVisible();
  await shot(page, "style-redo");
  expect(errors).toEqual([]);
});

test("上傳逐字稿、核可證言後採納", async ({ page }) => {
  await intakeToPains(page);
  await debateAndGap(page);
  await next(page, "evidence");
  await click(page, "上傳逐字稿");
  const upload = page.getByRole("dialog", { name: "上傳逐字稿" });
  await upload.getByLabel("逐字稿檔").setInputFiles({
    name: "訪談1.txt", mimeType: "text/plain",
    buffer: Buffer.from("訪員：你怎麼記帳？\n受訪者：我通常隔天就忘了花多少。\n受訪者：打很多欄位很麻煩，所以我放棄記帳。\n", "utf-8"),
  });
  await upload.getByLabel("同意範圍（必填）").fill("專案內部");
  await upload.getByRole("button", { name: "上傳" }).click();
  await expect(upload).toBeHidden();
  // 後端缺陷 E1：extract 回 running 時狀態還沒寫入、完成也不發事件，畫面不會自己更新。修好後拿掉這兩行。
  await page.waitForTimeout(3000);
  await page.reload();
  await click(page, "開啟報告");
  const report = page.getByRole("dialog", { name: "需求驗證結果" });
  await report.getByRole("button", { name: "核可" }).first().click();
  await report.getByRole("button", { name: "採納結論" }).click();
  await expect(report).toBeHidden();
  await next(page, "concept");
  await h1(page, "產品概念書");
  await shot(page, "concept-adopted");
});

/** 後端要用 e2e-real/fake_llm_server.py 啟動：可以讓模型故意失敗、花超過上限，並查送給模型的內容。 */
test("重新產生：四步各走成功、AI 失敗、到上限調高再試", async ({ page }) => {
  const api = process.env.INSIGHTDOCK_API ?? "http://127.0.0.1:18000";
  const demo = async (path: string) => (await page.request.get(`${api}/_demo/${path}`)).json();
  let limit = 5;

  async function redo(button: string, note: string) {
    await click(page, button);
    const dialog = page.getByRole("dialog", { name: button });
    await dialog.getByLabel(/^要怎麼改？/).fill(note);
    await dialog.getByRole("button", { name: "重新產生" }).click();
    await expect(dialog).toBeHidden();
  }
  const done = (note: string) => expect(page.getByRole("status").filter({ hasText: note }).filter({ hasText: "已依你的說明重新產生" })).toBeVisible({ timeout: 120_000 });

  async function threeWays(tag: string, button: string) {
    await test.step(`${tag} 成功`, async () => {
      await redo(button, `${tag}-ok`);
      await done(`${tag}-ok`);
      expect(await demo(`calls?contains=${tag}-ok`), "說明要進到送給模型的內容").toBeGreaterThan(0);
    });
    await test.step(`${tag} AI 失敗`, async () => {
      await demo("llm/fail");
      await redo(button, `${tag}-fail`);
      await expect(page.getByText("重新產生沒有完成")).toBeVisible({ timeout: 120_000 });
      await expect(page.getByRole("button", { name: button })).toBeVisible();
      await demo("llm/off");
    });
    await test.step(`${tag} 到上限`, async () => {
      await demo("llm/budget");
      await redo(button, `${tag}-budget`);
      await expect(page.getByText("花費到上限，這次沒有重新產生")).toBeVisible({ timeout: 120_000 });
      await click(page, "調高上限");
      const dialog = page.getByRole("dialog", { name: "調高上限" });
      limit *= 2;          // 每次假裝花掉目前上限；後端上限最多 100
      await dialog.getByLabel("新的上限（US$）").fill(String(limit));
      await dialog.getByRole("button", { name: "調高並重新產生" }).click();
      await done(`${tag}-budget`);
    });
  }

  await demo("llm/off");
  await intake(page);
  await threeWays("P05", "重新產生痛點");
  await page.getByRole("checkbox").first().check();
  await click(page, /^採納 1 個痛點/);

  await next(page, "debate");
  await threeWays("P06", "重新產生辯論");
  await click(page, "開啟報告");
  const report = page.getByRole("dialog", { name: "人設辯論結果" });
  await report.getByRole("group", { name: "哪些假設要排進驗證？" }).getByRole("checkbox").first().check();
  await report.getByRole("button", { name: "用問卷驗證假設" }).click();
  await next(page, "gap");
  await click(page, "下載問卷並往下");
  await next(page, "evidence");
  await click(page, "略過");

  await next(page, "concept");
  await threeWays("P09", "重新產生概念書");
  await page.getByRole("checkbox").first().check();
  await click(page, "開始設計介面");
  await page.getByRole("dialog", { name: "採用這份概念書？" }).getByRole("button", { name: "開始設計介面" }).click();

  await next(page, "style");
  await threeWays("P10", "重新產生風格提案");
  await page.getByRole("radio").first().check();
  await click(page, "做成原型");
  await next(page, "prototype");
});
