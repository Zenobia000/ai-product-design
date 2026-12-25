import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const PAGES = [
  "/", "/projects", "/projects/demo-discovery", "/projects/demo-upload", "/projects/demo-discovery/discovery/intake", "/projects/demo-pains/discovery/pains", "/projects/real-confirm_brief/discovery/intake", "/projects/real-select_pain/discovery/pains", "/projects/real-debate_decide/discovery/debate?view=report", "/projects/real-expert_decide/discovery/gap", "/projects/real-select_mvp/discovery/concept?view=report", "/projects/real-select_style/discovery/style", "/projects/real-trial/discovery/prototype", "/projects/demo-concept/discovery/concept", "/projects/demo-concept/discovery/concept?view=report", "/projects/demo-style/discovery/style", "/projects/demo-prototype/discovery/prototype", "/projects/demo-debate/discovery/debate", "/projects/demo-debate/discovery/debate?view=report", "/projects/demo-gap/discovery/gap", "/projects/demo-evidence/discovery/evidence", "/projects/demo-evidence/discovery/evidence?view=report", "/upload",
  "/projects/demo-upload/testing/personas", "/projects/demo-iteration/iteration/proposals", "/projects/demo-upload/decisions", "/nope",
];

for (const path of PAGES) {
  test(`axe 0 違規：${path}`, async ({ page }, info) => {
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.getByRole("status").filter({ hasText: "讀取中" })).toHaveCount(0);
    const result = await new AxeBuilder({ page }).analyze();
    expect(result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(", ")}`)).toEqual([]);
    await page.screenshot({ path: info.outputPath("1440.png"), fullPage: true });
  });
}
