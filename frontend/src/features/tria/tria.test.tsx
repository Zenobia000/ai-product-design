import { beforeEach, describe, expect, it } from "vitest";
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { db, seedTria } from "../../test/server";
import { renderApp } from "../../test/renderApp";

beforeEach(() => seedTria());

type User = ReturnType<typeof userEvent.setup>;

async function registerEvidence(user: User, content: string, issueTitle: string) {
  await user.click(screen.getByRole("button", { name: "登錄真人觀察" }));
  const dialog = await screen.findByRole("dialog", { name: "登錄真人觀察" });
  await user.type(within(dialog).getByLabelText("觀察內容（事實或原話）"), content);
  const round = within(dialog).getByLabelText("測試輪次");
  await waitFor(() => expect(round.querySelectorAll("option")).toHaveLength(2));
  await user.selectOptions(round, "round_1@1");
  await user.selectOptions(within(dialog).getByLabelText("同意或授權範圍"), "限內部研究使用（假資料）");
  const reviewer = within(dialog).getByLabelText("審核人");
  await waitFor(() => expect(reviewer.querySelectorAll("option").length).toBeGreaterThan(1));
  await user.selectOptions(reviewer, "alice");
  await user.click(within(dialog).getByLabelText(issueTitle));
  await user.click(within(dialog).getByRole("button", { name: "儲存" }));
  await screen.findByText("已登錄真人觀察。", { selector: ".banner" });
}

async function judge(user: User, issueTitle: string, verdict: string, reason: string) {
  await user.click(await screen.findByRole("link", { name: `判定：${issueTitle}` }));
  await screen.findByRole("heading", { level: 1, name: `判定：${issueTitle}` });
  await user.click(screen.getByLabelText(verdict));
  await user.type(screen.getByLabelText("理由"), reason);
  await user.click(screen.getByRole("button", { name: "送出判定" }));
}

describe("T1／T2 登錄真人證據（FR-TRIA-01~04、10）", () => {
  it("列出三個 AI 候選問題，真人證據數與 AI 觀察數分開，尚無證據時提示", async () => {
    renderApp("/projects/project_a/evidence");
    expect(await screen.findByRole("cell", { name: "找不到入口" })).toBeInTheDocument();
    expect(screen.getAllByText("尚無真人證據，無法判定。")).toHaveLength(3);
    expect(screen.getAllByText("AI 預檢")).toHaveLength(3);
    expect(screen.getByText("待判定 3・已判定 0")).toBeInTheDocument();
  });

  it("必填缺漏時列出全部缺項、焦點到第一個欄位、不送出", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await user.click(await screen.findByRole("button", { name: "登錄真人觀察" }));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByLabelText("觀察內容（事實或原話）")).toHaveFocus();
    await user.click(within(dialog).getByRole("button", { name: "儲存" }));
    expect(within(dialog).getByRole("alert")).toHaveTextContent(
      "還有必填欄位：觀察內容（事實或原話）、研究問題或任務（測試計畫）、測試輪次、同意或授權範圍、審核人。",
    );
    expect(within(dialog).getByLabelText("觀察內容（事實或原話）")).toHaveFocus();
    expect(db.calls.filter((c) => c.method === "POST")).toHaveLength(0);
  });

  it("選輪次後帶入該輪的測試計畫與原型版本；登錄後證據可回查五項並連到問題", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("cell", { name: "找不到入口" });
    await user.click(screen.getByRole("button", { name: "登錄真人觀察" }));
    const dialog = await screen.findByRole("dialog");
    const round = within(dialog).getByLabelText("測試輪次");
    await waitFor(() => expect(round.querySelectorAll("option")).toHaveLength(2));
    await user.selectOptions(round, "round_1@1");
    expect(within(dialog).getByLabelText("研究問題或任務（測試計畫）")).toHaveValue("plan_seed@1");
    expect(within(dialog).getByLabelText("產品版本（選填）")).toHaveValue("proto_1@1");
    await user.click(within(dialog).getByRole("button", { name: "取消" }));

    await registerEvidence(user, "P1：在方案頁找了一分鐘才看到年繳選項", "找不到入口");
    const post = db.calls.find((c) => c.method === "POST" && c.path.endsWith("/evidence"));
    expect(post?.key).toBeTruthy();
    expect(post?.body).toMatchObject({
      question_or_task_ref: { id: "plan_seed", version: 1 },
      round_ref: { id: "round_1", version: 1 },
      prototype_version_ref: { id: "proto_1", version: 1 },
      privacy_status: "sanitized",
    });
    const link = db.calls.find((c) => c.path.endsWith("/evidence-links"));
    expect(link?.body).toMatchObject({ expected_prev_version: 1 });
    expect(await screen.findByText("「P1：在方案頁找了一分鐘才看到年繳選項」")).toBeInTheDocument();
    expect(screen.getByText("連結問題：找不到入口")).toBeInTheDocument();
  });

  it("連結時版本已被推進（409）會重抓最新版再連一次，證據不重複建立", async () => {
    const user = userEvent.setup();
    db.linkConflictNext = 1;
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("cell", { name: "找不到入口" });
    await registerEvidence(user, "P1", "找不到入口");
    const links = db.calls.filter((c) => c.path.endsWith("/evidence-links"));
    expect(links).toHaveLength(2);
    expect(db.evidence.size).toBe(1);
    expect(db.issues.get("cand-001")?.evidence_ids).toHaveLength(1);
  });
});

describe("T3 判定（FR-TRIA-05~07、09）", () => {
  it("沒有真人證據時判「支持」在前端就擋下，不送出", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await judge(user, "找不到入口", "支持", "x");
    expect(await screen.findByRole("alert")).toHaveTextContent("需先連結可回查的真人觀察。");
    expect(db.calls.filter((c) => c.path.endsWith("/judgments"))).toHaveLength(0);
  });

  it("沒有真人證據也可以判「反駁」（使用者 2026-12-21 決定）", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await judge(user, "文案誤解", "反駁", "誤解來自價格單位，不是方案文案");
    expect(await screen.findByText("「文案誤解」已判定為反駁。", { selector: ".banner" })).toBeInTheDocument();
  });

  it("理由空白不送出，焦點到理由欄", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await user.click(await screen.findByRole("link", { name: "判定：流程過長" }));
    await screen.findByRole("heading", { level: 1, name: "判定：流程過長" });
    await user.click(screen.getByLabelText("證據不足"));
    await user.click(screen.getByRole("button", { name: "送出判定" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("請填寫判定理由。");
    expect(screen.getByLabelText("理由")).toHaveFocus();
  });

  it("三題依種子判定：支持（附真人證據）／反駁／證據不足；判定人讀 created_by；整輪顯示 PARTIAL", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/evidence");
    await screen.findByRole("cell", { name: "找不到入口" });
    await registerEvidence(user, "P1：在方案頁找了一分鐘才看到年繳選項", "找不到入口");

    await judge(user, "找不到入口", "支持", "P1 花一分鐘才找到入口");
    await screen.findByText("「找不到入口」已判定為支持。", { selector: ".banner" });
    const supported = db.calls.find((c) => c.path.endsWith("/cand-001/judgments"));
    expect(supported?.body).toMatchObject({ verdict: "supported", evidence_ids: [{ id: expect.any(String), version: 1 }] });

    await judge(user, "文案誤解", "反駁", "誤解來自價格單位，不是方案文案");
    await screen.findByText("「文案誤解」已判定為反駁。", { selector: ".banner" });
    await judge(user, "流程過長", "證據不足", "只有一位，且原因不明");
    await screen.findByText("「流程過長」已判定為證據不足。", { selector: ".banner" });

    const rows = screen.getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getAllByRole("cell")[4].querySelector(".tag")?.textContent)).toEqual([
      "支持",
      "反駁",
      "證據不足",
    ]);
    expect(within(rows[0]).getByText(/alice・/)).toBeInTheDocument();
    expect(screen.getByText(/流程跑完但未達標（PARTIAL）：以下問題仍為證據不足——流程過長。/)).toBeInTheDocument();
  });

  it("他案 carol 開證據判定看到無權限", async () => {
    renderApp("/projects/project_a/evidence", "carol");
    expect(await screen.findByRole("alert")).toHaveTextContent("找不到這個專案，或你不是這個專案的成員。");
  });
});
