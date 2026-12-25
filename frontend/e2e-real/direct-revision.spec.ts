/**
 * 做過人設、還沒跑內測，就在原型頁直接寫修改說明（改版沒有方案）。接真後端（假模型＋劇本假 AI）：
 *   E2E_DIRECT=1 npx playwright test -c playwright.real.config.ts direct-revision
 */
import { expect, test, type APIRequestContext } from "@playwright/test";

test.skip(!process.env.E2E_DIRECT, "需要 UXT_FAKE_AI=scripted 的後端");

const NOTE = "整串找不到時改用最接近的書";
const get = async (api: APIRequestContext, path: string) => (await api.get(`/api${path}`)).json();
const settled = async (api: APIRequestContext, pid: string) => {
  await expect.poll(async () => (await get(api, `/projects/${pid}`)).status, { timeout: 120_000 }).toMatch(/waiting|failed|delivered/);
  return get(api, `/projects/${pid}`);
};

/** 用 API 走到原型頁並產生人設。 */
async function toTrialWithPersonas(api: APIRequestContext) {
  const pid: string = (await (await api.post("/api/projects", { data: { idea: "幫大學生交換二手教科書的平台" } })).json()).id;
  for (let step = 0; step < 40; step++) {
    const { pending_checkpoint: cp } = await settled(api, pid);
    if (cp?.kind === "trial") break;
    if (!cp) await api.post(`/api/projects/${pid}/messages`, { data: { content: "同校大學生" } });
    else {
      const ids: string[] = cp.options.map((o: { id: string }) => o.id);
      await api.post(`/api/projects/${pid}/checkpoints/${cp.id}/decision`, { data: { option_ids: [ids.find((x) => x === "approve" || x === "skip") ?? ids[0]] } });
    }
    await new Promise((done) => setTimeout(done, 1000));
  }
  await api.post(`/api/projects/${pid}/testing/personas/generate`, { data: { note: null } });
  await expect.poll(async () => (await get(api, `/projects/${pid}/testing/personas`)).job.status, { timeout: 60_000 }).not.toBe("running");
  return pid;
}

test("直接寫說明改版：完成頁列出原話；沒改到時回原型頁寫得了", async ({ page }) => {
  const api = page.request;
  const pid = await toTrialWithPersonas(api);
  const revisions = () => get(api, `/projects/${pid}/iteration/revisions`);
  const write = async () => {
    await page.goto(`/projects/${pid}/discovery/prototype`);
    await page.getByRole("button", { name: "需要修改" }).click();
    await page.getByLabel("要改什麼？").fill(NOTE);
    await page.getByRole("button", { name: "送出修改" }).click();
  };

  await write();
  await expect.poll(async () => (await revisions()).at(-1)?.status, { timeout: 180_000 }).toBe("completed");
  await page.goto(`/projects/${pid}/iteration/revisions/2`);
  await expect(page.getByRole("heading", { name: "你要求的修改" })).toBeVisible();
  await expect(page.locator("main").getByText(NOTE)).toBeVisible();
  await expect(page.getByText(/0 項/)).toHaveCount(0);

  await settled(api, pid);
  await write();
  await expect.poll(async () => (await revisions()).at(-1)?.status, { timeout: 180_000 }).toBe("no_change");
  await page.goto(`/projects/${pid}/iteration/revising`);
  await expect(page.getByRole("heading", { name: "你要求的修改（沒有改到）" })).toBeVisible();
  await expect(page.getByRole("button", { name: "加註意見再改" })).toHaveCount(0);
  await page.getByRole("link", { name: "回原型頁再寫一次" }).click();
  await expect(page.getByRole("button", { name: "需要修改" })).toBeVisible();
});
