import { beforeEach, describe, expect, it } from "vitest";
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { db, seedTria } from "../../test/server";
import { renderApp } from "../../test/renderApp";

/** 種子：cand-001 支持（附真人證據）、cand-002 反駁、cand-003 證據不足（對齊 demo 腳本）。 */
function seedJudged() {
  seedTria();
  db.evidence.set("ev_1", {
    schema_version: "1", id: "ev_1", version: 1, prev_version: null, project_id: "project_a", created_by: "alice",
    created_at: "2026-12-21T04:00:00Z", sensitivity: "unknown", review_flag: "none", kind: "human_observation",
    privacy_status: "sanitized", content: "P1：在方案頁找了一分鐘才看到年繳選項",
    question_or_task_ref: { id: "plan_seed", version: 1 }, round_ref: { id: "round_1", version: 1 },
    consent_scope: "限內部研究使用（假資料）", reviewer_id: "alice", prototype_version_ref: { id: "proto_1", version: 1 },
    usable: true, retracted: false,
  });
  db.issues.get("cand-001")!.evidence_ids = [{ id: "ev_1", version: 1 }];
  const j = (issue: string, verdict: string, reason: string) =>
    db.judgments.push({ id: `j_${issue}`, version: 1, created_by: "alice", created_at: "2026-12-21T04:10:00Z", issue_ref: { id: issue, version: 1 }, verdict, reason, evidence_ids: [] });
  j("cand-001", "supported", "P1 花一分鐘才找到入口");
  j("cand-002", "refuted", "誤解來自價格單位，不是方案文案");
  j("cand-003", "insufficient", "只有一位，且原因不明");
}

beforeEach(() => seedJudged());

describe("R1 改版方案入口（FR-REDS-01）", () => {
  it("只有「支持」可提交；反駁、證據不足顯示原因", async () => {
    renderApp("/projects/project_a/redesign");
    expect(await screen.findByRole("link", { name: "提交改版方案：找不到入口" })).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: /提交改版方案/ })).toHaveLength(1);
    expect(screen.getByText("判定為反駁，不需改版")).toBeInTheDocument();
    expect(screen.getByText("證據不足，先補真人觀察")).toBeInTheDocument();
  });
});

describe("R2 → R3 提交與核可（FR-REDS-02~05）", () => {
  it("缺必填時列出全部缺項、不送出", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/redesign/new?issue=cand-001");
    await screen.findByRole("heading", { level: 1, name: "提交改版方案：找不到入口" });
    await user.click(screen.getByRole("button", { name: "提交" }));
    expect(screen.getByRole("alert")).toHaveTextContent("還有必填欄位：改動內容、預期改善、新版原型名稱、新版原型連結。");
    expect(screen.getByLabelText("改動內容")).toHaveFocus();
    expect(db.calls.filter((c) => c.path.endsWith("/proposals") && c.method === "POST")).toHaveLength(0);
  });

  it("提交後待 PM 核可、不可複測；PM 核可這個版本後可複測，並顯示核可紀錄", async () => {
    const user = userEvent.setup();
    renderApp("/projects/project_a/redesign/new?issue=cand-001", "bob");
    await screen.findByRole("heading", { level: 1, name: "提交改版方案：找不到入口" });
    expect(await screen.findByText("「P1：在方案頁找了一分鐘才看到年繳選項」")).toBeInTheDocument();
    await user.type(screen.getByLabelText("改動內容"), "方案頁頂端加入年繳／月繳切換");
    await user.type(screen.getByLabelText("預期改善"), "受測者 30 秒內找到年繳入口");
    await user.type(screen.getByLabelText("新版原型名稱"), "proto-subscribe v4");
    await user.type(screen.getByLabelText("新版原型連結"), "https://prototype.example.test/subscribe-v4/");
    await user.click(screen.getByRole("button", { name: "提交" }));

    expect(await screen.findByText("已提交改版方案 v1，等待 PM 核可。核可前不能進入複測。", { selector: ".banner" })).toBeInTheDocument();
    expect(screen.getByText("待 PM 核可", { selector: ".tag" })).toBeInTheDocument();
    expect(screen.getByText("否：需 PM 核可最新版本")).toBeInTheDocument();
    const post = db.calls.find((c) => c.path.endsWith("/cand-001/proposals"));
    expect(post?.key).toBeTruthy();
    expect(post?.body).toEqual({
      change_summary: "方案頁頂端加入年繳／月繳切換",
      expected_improvement: "受測者 30 秒內找到年繳入口",
      new_prototype: { label: "proto-subscribe v4", url: "https://prototype.example.test/subscribe-v4/" },
    });

    await user.click(screen.getByRole("button", { name: "核可這個版本（v1）" }));
    expect(await screen.findByText("已核可 v1，可以進入複測。尚不代表問題已改善。", { selector: ".banner" })).toBeInTheDocument();
    const rec = screen.getByRole("heading", { name: "核可紀錄" }).closest(".card") as HTMLElement;
    expect(within(rec).getByText("bob")).toBeInTheDocument();
    expect(within(rec).getByText("核可")).toBeInTheDocument();
    expect(screen.getByText("已核可・待複測", { selector: ".tag" })).toBeInTheDocument();
    expect(screen.getByText("是")).toBeInTheDocument();
    await waitFor(() => expect(rec).toHaveFocus());
    const approval = db.calls.find((c) => c.path.endsWith("/approval"));
    expect(approval?.body).toMatchObject({ outcome: "approved", proposal_ref: { version: 1 } });
  });

  it("核可時版本已被取代（409 stale_version）：不寫入，提示並可重抓最新版", async () => {
    const user = userEvent.setup();
    db.proposals.set("prop_x", {
      schema_version: "1", id: "prop_x", version: 1, project_id: "project_a", created_by: "bob", created_at: "2026-12-21T04:20:00Z",
      issue_ref: { id: "cand-001", version: 2 }, evidence_ids: [{ id: "ev_1", version: 1 }], change_summary: "a",
      expected_improvement: "b", new_prototype_version_ref: { id: "proto_1", version: 1 }, status: "pending_approval",
      retest_ready: false, approval: null,
    });
    renderApp("/projects/project_a/redesign/prop_x");
    const btn = await screen.findByRole("button", { name: "核可這個版本（v1）" });
    db.proposals.get("prop_x")!.version = 2; // 設計師在 PM 檢視期間存了新版
    await user.click(btn);
    expect(await screen.findByRole("alert")).toHaveTextContent("這個版本已被新版取代，核可不適用。");
    await waitFor(() => expect(screen.getByRole("button", { name: "查看最新版本" })).toHaveFocus());
    expect(db.proposals.get("prop_x")!.approval).toBeNull();
    await user.click(screen.getByRole("button", { name: "查看最新版本" }));
    expect(await screen.findByRole("button", { name: "核可這個版本（v2）" })).toBeInTheDocument();
  });
});
