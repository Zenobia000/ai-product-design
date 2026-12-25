/** D5：右欄對話停在最新一則；使用者往上捲時不拉回。用攔截 /api 的假後端，資料取自真後端錄音。 */
import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const real = JSON.parse(readFileSync(new URL("../../src/features/discovery/fixtures/real.json", import.meta.url), "utf-8"));
const gate = real.gates.select_pain;

test("對話跟著最新訊息，往上捲之後不拉回", async ({ page }) => {
  test.skip(Boolean(process.env.E2E_PROJECT), "只用假後端");
  const template = gate.messages[0];
  const messages = Array.from({ length: 40 }, (_, i) => ({ ...template, id: `m${i}`, role: "assistant", content: `第 ${i + 1} 則訊息`, meta: null }));
  const add = () => messages.push({ ...template, id: `m${messages.length}`, role: "assistant", content: `第 ${messages.length + 1} 則訊息`, meta: null });
  const reads: Record<string, unknown> = { "": gate.snapshot, "/checkpoints": gate.checkpoints, "/artifacts": gate.artifacts, "/usage": gate.usage, "/tasks": gate.tasks };

  await page.route((url) => url.pathname.startsWith("/api/"), async (route) => {
    const path = new URL(route.request().url()).pathname.replace(/^\/api\/projects\/chat/, "");
    if (route.request().method() === "POST") { add(); return route.fulfill({ status: 202, json: {} }); }
    if (path === "/messages") return route.fulfill({ json: messages });
    if (path === "/events") return route.fulfill({ status: 204, body: "" });
    if (path in reads) return route.fulfill({ json: path === "" ? { ...gate.snapshot, id: "chat", waiting_for: { type: "message" } } : reads[path] });
    return route.fulfill({ json: path === "/api/projects" ? [] : {} });
  });

  await page.goto("/projects/chat/discovery/pains");
  const chat = page.getByRole("list", { name: "對話紀錄" });
  const fromBottom = () => chat.evaluate((el) => el.scrollHeight - el.scrollTop - el.clientHeight);
  const top = () => chat.evaluate((el) => el.scrollTop);
  const send = async () => {
    await page.getByLabel("補充或提問").fill("再多找一些");
    await page.getByRole("button", { name: "傳送訊息" }).click();
    await expect(chat.getByRole("listitem")).toHaveCount(messages.length);
  };

  await expect(chat.getByRole("listitem")).toHaveCount(40);
  expect(await chat.evaluate((el) => el.scrollHeight > el.clientHeight), "對話要長到需要捲動").toBe(true);
  await expect.poll(fromBottom).toBeLessThan(2); // 打開時在最新

  await chat.evaluate((el) => el.scrollTo(0, 0));
  await page.waitForTimeout(100); // 等 scroll 事件
  await send();
  expect(await top()).toBe(0); // 新訊息不把人拉回去

  await chat.evaluate((el) => el.scrollTo(0, el.scrollHeight));
  await page.waitForTimeout(100);
  await send();
  await expect.poll(fromBottom).toBeLessThan(2); // 回到底部後恢復跟隨
});
