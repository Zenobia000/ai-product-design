/**
 * 1→100 的循環，一條一條實際點過。
 *   假後端：npx playwright test -c e2e/loops/playwright.config.ts
 *   真後端：E2E_PROJECT=<專案 id> INSIGHTDOCK_API=<後端網址> npx playwright test -c e2e/loops/playwright.config.ts
 * 真後端會花模型費用並改動該專案；要用已完成至少一次改版、還沒結案的專案，標 @fake 的情境會略過。
 */
import { expect, test as base, type Page } from "@playwright/test";
import { FakeBackend, PID, type Seed } from "./fake-backend";

const REAL = process.env.E2E_PROJECT;
const P = `/projects/${REAL ?? PID}`;
const WAIT = REAL ? 10 * 60_000 : 15_000;

const test = base.extend<{ seed: Seed; backend: FakeBackend | undefined }>({
  seed: [{}, { option: true }],
  backend: [async ({ page, seed }, use) => {
    const fake = REAL ? undefined : new FakeBackend(seed);
    await fake?.install(page);
    await use(fake);
    expect(fake?.violations ?? [], "送出了契約不接受的寫入").toEqual([]);
  }, { auto: true }],
});

const title = (page: Page) => page.getByRole("heading", { level: 1 });
const card = (page: Page) => page.locator("section", { hasText: "接下來要做什麼？" }).last();
const dialog = (page: Page) => page.getByRole("dialog");

/** 到最新的改版完成頁。 */
async function openDone(page: Page) {
  await page.goto(`${P}/iteration/revising`);
  await page.getByRole("link", { name: /看 v\d+ 的結果/ }).click();
  await expect(title(page)).toHaveText(/改版完成/);
}
async function choose(page: Page, option: string) {
  await card(page).getByRole("radio", { name: new RegExp(`^${option}`) }).check({ force: true });
}
const confirm = (page: Page) => card(page).getByRole("button", { name: "確認", exact: true }).click();
async function finish(page: Page) {
  await openDone(page);
  await choose(page, "結案");
  await confirm(page);
  await dialog(page).getByRole("button", { name: "結案", exact: true }).click();
  await expect(page).toHaveURL(/\/iteration\/closing-prd$/, { timeout: WAIT });
}

test("再測一輪 → 報告 → 選方案 → 改完是新版本", async ({ page }) => {
  await openDone(page);
  const before = Number(/v(\d+)/.exec(await title(page).innerText())![1]);
  await confirm(page); // 預選就是「再測一輪」
  await expect(page).toHaveURL(/\/testing\/runs\/[^/]+$/);
  await expect(page).toHaveURL(/\/report$/, { timeout: WAIT });
  await page.getByRole("button", { name: "依這份報告改介面" }).click();
  await expect(title(page)).toHaveText("改版方案比較");
  const generate = page.getByRole("button", { name: "產生方案", exact: true });
  const first = page.getByRole("radio", { name: /方案 A/ });
  await expect(generate.or(first).first()).toBeVisible();
  if (await generate.isVisible()) await generate.click();
  await expect(first).toBeVisible({ timeout: WAIT });
  await first.check({ force: true });
  await page.getByRole("button", { name: "照這個方案改" }).click();
  await dialog(page).getByRole("button", { name: "開始修改" }).click();
  await expect(page).toHaveURL(/\/iteration\/revising$/);
  await expect(title(page)).toHaveText(`改版完成：v${before + 1}`, { timeout: WAIT });
});

test("再改一次：加註意見，意見有送出", async ({ page, backend }) => {
  await openDone(page);
  await choose(page, "再改一次");
  await card(page).getByLabel("意見").fill("按鈕再大一點");
  await confirm(page);
  await expect(page).toHaveURL(/\/iteration\/proposals/);
  if (backend) expect(backend.writes.at(-1)!.body).toMatchObject({ action: "revise", note: "按鈕再大一點" });
});

test("再改一次：換另一案", async ({ page }) => {
  await openDone(page);
  await choose(page, "再改一次");
  await card(page).getByLabel("怎麼改").selectOption({ label: "換另一案" });
  await confirm(page);
  await expect(page).toHaveURL(/\/iteration\/(revising|revisions\/\d+)$/);
});

test("再改一次：從舊版改起，版號有送出", async ({ page, backend }) => {
  await openDone(page);
  await choose(page, "再改一次");
  await card(page).getByLabel("怎麼改").selectOption({ label: "從舊版改起" });
  await card(page).getByLabel("從哪一版改起").selectOption({ label: "v1" });
  await confirm(page);
  await expect(page).toHaveURL(/\/iteration\/proposals/);
  if (backend) expect(backend.writes.at(-1)!.body).toMatchObject({ action: "revise", base_version: 1 });
});

async function goBack(page: Page, step: string) {
  await openDone(page);
  await choose(page, "回到前面的步驟");
  await card(page).getByLabel("回到哪一步").selectOption({ label: step });
  await confirm(page);
  await dialog(page).getByRole("button", { name: "確認重做" }).click();
}

test("回到受測人設", async ({ page }) => {
  await goBack(page, "受測人設");
  await expect(page).toHaveURL(/\/testing\/personas$/);
});

test.describe("0→1 專案 @fake", () => {
  test.skip(Boolean(REAL), "需要指定的起始狀態");

  for (const [label, path] of [["概念書", "concept"], ["視覺提案", "style"]] as const) {
    test.describe(() => {
      test.use({ seed: { mode: "0to1" } });
      test(`回到${label}，會到對的頁`, async ({ page }) => {
        await goBack(page, label);
        await expect(page).toHaveURL(new RegExp(`/discovery/${path}`));
      });
    });
  }

  test.describe(() => {
    test.use({ seed: { mode: "0to1", needsDecision: "select_style" } });
    test("改版途中要重新決定：到視覺提案，決定完回到改版", async ({ page }) => {
      await page.goto(`${P}/iteration/revising`);
      await page.getByRole("button", { name: "前往決定" }).click();
      await expect(page).toHaveURL(/\/discovery\/style/);
      await page.getByRole("radio", { name: /範例選項/ }).check({ force: true });
      await page.getByRole("button", { name: "做成原型" }).click();
      await expect(page).toHaveURL(/\/iteration\/(revising|revisions\/\d+)/);
    });
  });

  test.describe(() => {
    test.use({ seed: { mode: "0to1", closed: true } });
    for (const step of ["intake", "concept", "style"]) {
      test(`結案後 ${step} 不能修改`, async ({ page }) => {
        test.fail(true, "P04～P11 的結案停用由工程開發1 實作中；完成後這裡會變成非預期通過，屆時移除本行");
        await page.goto(`${P}/discovery/${step}`);
        await expectClosed(page);
      });
    }
  });
});

/** 結案後：說明與出路看得到，會寫入的按鈕都不在。 */
async function expectClosed(page: Page) {
  await expect(page.getByText("專案已結案，重新打開後才能修改")).toBeVisible();
  await expect(page.getByRole("complementary", { name: "對話與決定" }).locator('a[href$="/iteration/closing-prd"]')).toBeVisible();
  const writes = /重新產生|產生方案|新增人設|新增任務|開始內測|依這份報告|再測|測目前版本|照這個方案改|選這個|重做|傳送訊息|刪除|^改|^確認$/;
  await expect(page.getByRole("button", { name: writes })).toHaveCount(0);
}

test("結案要再次確認；結案後不能修改；重新打開後可以繼續", async ({ page }) => {
  await finish(page);
  await expect(title(page)).toHaveText("結案 PRD 與上線成效");
  const run = await page.getByRole("link", { name: "看依據的內測" }).first().getAttribute("href", { timeout: WAIT });
  for (const path of [`${P}/testing/personas`, run!, `${P}/iteration/proposals`]) {
    await test.step(`結案後 ${path}`, async () => {
      await page.goto(path);
      await expectClosed(page);
    });
  }
  await page.goto(`${P}/iteration/closing-prd`);
  await page.getByRole("button", { name: "重新打開專案" }).click();
  await dialog(page).getByRole("button", { name: "重新打開", exact: true }).click();
  await expect(title(page)).toHaveText(/改版完成/);
  await expect(card(page).getByRole("button", { name: "確認", exact: true })).toBeVisible();
  await page.goto(`${P}/iteration/closing-prd`);
  await expect(page.getByText("依舊版產生")).toBeVisible();
});

test.describe("特定起始狀態 @fake", () => {
  test.skip(Boolean(REAL), "需要指定的起始狀態");

  test.describe(() => {
    test.use({ seed: { closed: true, noRevision: true } });
    test("沒改過版就結案，重新打開後回最近一輪報告", async ({ page }) => {
      await page.goto(`${P}/iteration/closing-prd`);
      await page.getByRole("button", { name: "重新打開專案" }).click();
      await dialog(page).getByRole("button", { name: "重新打開", exact: true }).click();
      await expect(page).toHaveURL(/\/testing\/runs\/[^/]+\/report$/);
    });
  });

  test.describe(() => {
    test.use({ seed: { editable: false } });
    test("AI 不能直接改時，結案也要先確認", async ({ page, backend }) => {
      await page.goto(`${P}/iteration/proposals`);
      await page.getByRole("button", { name: "結案", exact: true }).click();
      await expect(dialog(page)).toBeVisible();
      expect(backend!.writes).toEqual([]);
      await dialog(page).getByRole("button", { name: "結案", exact: true }).click();
      await expect(page).toHaveURL(/\/iteration\/closing-prd$/);
    });
  });
});
