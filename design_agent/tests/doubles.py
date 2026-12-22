"""隔離測試替身。所有產物皆帶 is_test 標記，不是正式研究、審核、選擇或交接。

- MockLLM：依提示詞內容回傳符合 Schema 的 JSON（只用於驗證流程與協議，不代表真實生成品質）
- ScriptedReview：依腳本回覆審核結果（reviewer_kind = test_double）
- MemoryResearchInput / MemoryOutput：實作同一契約的替代端點，用來驗證 Adapter 可替換性
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any

from design_master.core.errors import LLMError
from design_master.ports import DesignOutputPort, LLMProviderPort, ResearchInputPort, ReviewPort
from design_master.ports.contracts import (
    HandoffPackage,
    HandoffResult,
    LLMResult,
    PackageListing,
    PackageRef,
    PublishRequest,
    PublishResult,
    ResearchPackage,
    ReviewRequest,
    ReviewResult,
    ReviewSubmission,
    SupplementAck,
    SupplementRequest,
)

VOCAB = {
    "A": ["語音速記", "對話助理", "即時字幕", "口述摘要", "聊天回顧", "語意追問", "語音標記", "會話匯出"],
    "B": ["看板分欄", "拖曳排序", "卡片標籤", "泳道檢視", "里程碑牆", "批次歸檔", "欄位篩選", "圖釘置頂"],
    "C": ["排程觸發", "規則引擎", "批次管線", "自動派工", "異常警示", "定時報表", "條件路由", "鏈式任務"],
    "M": ["混合入口", "整合視圖", "雙軌流程", "合併面板", "共用索引", "交叉檢視", "融合清單", "組合匯出"],
}
ARCH = {
    "A": ["語音閘道", "對話引擎", "轉錄服務"],
    "B": ["看板服務", "卡片儲存", "即時同步"],
    "C": ["排程器", "規則服務", "工作佇列"],
    "M": ["整合層", "混合服務", "共用儲存"],
}


class MockLLM(LLMProviderPort):
    mode = "test_double"
    name = "Mock LLM（測試替身）"
    model = "mock-llm（測試）"

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.invalid_first: dict[str, int] = defaultdict(int)  # purpose 關鍵字 → 先回幾次無效 JSON
        self.always_invalid = False
        self.raise_error = False
        self.skip_req_first: int = 0  # core 階段前 N 次故意漏掉第一個 must 需求
        self.inject_forbidden: str = ""  # 在功能中放入禁止詞
        self.same_proposals = False  # 讓三方案幾乎相同
        self.extract_payload: dict | None = None
        self.fail_pid: str = ""  # 這個方案的 core 永遠漏掉需求（模擬只產出部分方案＝PARTIAL）
        self.proto_html: str = ""  # PROTOTYPE_GENERATOR=llm 時回傳的 HTML（空＝產生合格範例）

    # ------------------------------------------------------------------
    def complete(self, system: str, user: str, json_schema: dict[str, Any] | None = None) -> LLMResult:
        kind = self._kind(user)
        self.calls.append(kind)
        if self.raise_error:
            raise LLMError("模擬網路錯誤")
        if self.always_invalid or self.invalid_first.get(kind, 0) > 0:
            if not self.always_invalid:
                self.invalid_first[kind] -= 1
            return LLMResult(content="這不是 JSON", model=self.model, prompt_tokens=10, completion_tokens=5)
        data = getattr(self, f"_{kind}")(user)
        return LLMResult(content=json.dumps(data, ensure_ascii=False), model=self.model,
                         prompt_tokens=len(user) // 2, completion_tokens=200)

    @staticmethod
    def _kind(user: str) -> str:
        if "抽取產品設計需要的結構化資訊" in user:
            return "extract"
        if "自主提出 3 個" in user:
            return "strategies"
        if "第 1 部分" in user:
            return "core"
        if "第 2 部分" in user:
            return "ux"
        if "第 3 部分" in user:
            return "system"
        if "互動原型提出修改" in user:
            return "proto_ux"
        if "單檔 HTML 互動原型" in user:
            return "proto_html"
        return "ping"

    @staticmethod
    def _pid(user: str) -> str:
        m = re.search(r"方案 ([A-Z]\d*)：", user)
        return m.group(1) if m else "A"

    def _ping(self, user: str) -> dict:
        return {"ok": True, "message": "測試"}

    def _extract(self, user: str) -> dict:
        if self.extract_payload is not None:
            return self.extract_payload
        sid = re.search(r"只能使用：([A-Za-z0-9_\-]+)", user).group(1)
        return {
            "product_goals": [{"text": "縮短研究到交付的時間", "status": "CONFIRMED", "source_ids": [sid]}],
            "target_users": [{"text": "UX 研究員", "status": "CONFIRMED", "source_ids": [sid]}],
            "business_requirements": [
                {"text": "研究員可匯入訪談逐字稿", "priority": "must", "status": "CONFIRMED", "source_ids": [sid]},
                {"text": "PM 可核可改版方向", "priority": "must", "status": "CONFIRMED", "source_ids": [sid]},
            ],
            "features": {"required": [], "optional": [], "forbidden": [
                {"text": "自動招募受訪者", "keywords": ["招募"], "status": "CONFIRMED", "source_ids": [sid]}]},
            "constraints": [{"text": "只能使用已授權資料", "category": "legal", "hard": True, "status": "CONFIRMED", "source_ids": [sid]}],
            "glossary": [{"term": "逐字稿", "english": "Transcript", "definition": "訪談文字紀錄", "source_ids": [sid]}],
        }

    def _strategies(self, user: str) -> dict:
        names = [("語音優先工作台", "以對話與語音輸入為主"), ("看板協作中樞", "以視覺看板管理研究到交付"),
                 ("自動化管線", "以排程與規則自動推進流程")]
        if self.same_proposals:
            names = [("標準工作台甲", "一般工作台"), ("標準工作台乙", "一般工作台"), ("標準工作台丙", "一般工作台")]
        return {"strategies": [
            {"key": k, "name": n, "strategy": s, "rationale": "依 REQ-001", "tradeoffs": ["速度", "彈性"],
             "differentiators": [f"{n}差異一", f"{n}差異二", f"{n}差異三"], "best_for": "測試情境"}
            for k, (n, s) in zip("ABC", names)]}

    def _core(self, user: str) -> dict:
        pid = self._pid(user)
        must = re.search(r"每一條 must 需求（([^）]*)）", user)
        must_ids = [x for x in (must.group(1).split("、") if must else []) if x]
        hard = re.search(r"每一條硬限制（([^）]*)）", user)
        hard_ids = [x for x in (hard.group(1).split("、") if hard else []) if x and x != "無"]
        if self.skip_req_first > 0 and must_ids:
            self.skip_req_first -= 1
            must_ids = must_ids[1:]
        if self.fail_pid and pid == self.fail_pid:
            must_ids = must_ids[1:]
        vocab = VOCAB["A" if self.same_proposals else pid[0]]
        feats = []
        for i, rid in enumerate(must_ids):
            title = vocab[i % len(vocab)] + ("（含招募）" if self.inject_forbidden and i == 0 else "")
            feats.append({"id": f"FR-{i + 1}", "title": title, "description": f"{title}功能", "req_ids": [rid],
                          "priority": "must", "kind": "ui"})
        feats.append({"id": f"FR-{len(feats) + 1}", "title": vocab[-1], "description": "背景同步", "req_ids": [],
                      "priority": "should", "kind": "background"})
        return {
            "overview": f"方案 {pid} 概述", "goals": ["目標一"], "target_users": ["研究員"],
            "features": feats,
            "acceptance": [{"id": f"AC-{i + 1}", "feature_id": f["id"], "given": "已登入", "when": f"使用{f['title']}",
                            "then": "看到結果"} for i, f in enumerate(feats)],
            "nfrs": [{"id": "NFR-1", "category": "效能", "scenario": "開啟頁面", "metric": "P95", "target": "UNKNOWN",
                      "verification": "壓測", "status": "PROPOSED"}],
            "modules": [{"id": "MOD-1", "name": f"{vocab[0]}模組", "responsibility": "核心", "feature_ids": [f["id"] for f in feats]}],
            "roadmap": [{"order": 1, "name": "MVP", "feature_ids": [f["id"] for f in feats], "goal": "上線"}],
            "out_of_scope": ["行動版"],
            "constraint_compliance": [{"constraint_id": c, "approach": "僅處理已授權資料"} for c in hard_ids],
        }

    def _ux(self, user: str) -> dict:
        pid = self._pid(user)
        fids = re.findall(r"^- (\S+-FR-\d+)｜.*（ui）", user, flags=re.M)
        vocab = VOCAB["A" if self.same_proposals else pid[0]]
        screens = []
        for i, fid in enumerate(fids):
            screens.append({
                "id": f"UI-{i + 1}", "name": f"{vocab[i % len(vocab)]}畫面", "purpose": "操作", "feature_ids": [fid],
                "component_ids": [f"CMP-{i + 1}"],
                "layout": [{"name": "頂部導覽", "x": 0, "y": 0, "w": 12, "h": 1},
                           {"name": "側欄", "x": 0, "y": 1, "w": 3, "h": 4},
                           {"name": f"{vocab[i % len(vocab)]}主區", "x": 3, "y": 1, "w": 9, "h": 4, "component_ids": [f"CMP-{i + 1}"]}],
                "states": {"default": "正常", "loading": "載入中", "empty": "沒有資料", "error": "錯誤提示"},
            })
        return {
            "screens": screens,
            "components": [{"id": f"CMP-{i + 1}", "name": f"{vocab[i % len(vocab)]}元件", "type": "panel",
                            "states": ["default", "hover"], "interactions": ["點擊"], "tokens": ["primary"]}
                           for i in range(len(fids))],
            "design_tokens": {"colors": {"primary": "#2F5BEA", "surface": "#FFFFFF"}, "typography": {"body": "Noto Sans TC 14/400"},
                              "spacing": {"md": "16px"}, "radius": {"md": "8px"}, "shadow": {"card": "0 1px 3px #0002"},
                              "style_notes": f"{vocab[0]}風格"},
            "flows": [{"id": "FLOW-1", "name": f"{vocab[0]}流程", "feature_ids": fids[:1],
                       "steps": [{"id": "S1", "actor": "研究員", "action": f"開啟{vocab[0]}", "screen_id": "UI-1", "next": ["S2"]},
                                 {"id": "S2", "actor": "系統", "action": f"{vocab[1]}處理", "next": ["S3"]},
                                 {"id": "S3", "actor": "研究員", "action": f"確認{vocab[2]}結果", "screen_id": "UI-1"}]}],
        }

    def _system(self, user: str) -> dict:
        pid = self._pid(user)
        arch = ARCH["A" if self.same_proposals else pid[0]]
        fid = re.search(r"^- (\S+-FR-\d+)｜", user, flags=re.M)
        return {
            "architecture": {"summary": f"{arch[0]}架構", "components": [{"name": a, "responsibility": "處理", "technology": f"{a}技術"} for a in arch],
                             "data_flows": [f"瀏覽器 → {arch[0]}"]},
            "data_entities": [{"id": "DATA-1", "name": "研究專案", "fields": [{"name": "id", "type": "uuid", "required": True}],
                               "feature_ids": [fid.group(1)] if fid else []}],
            "tech_stack": [{"area": "前端", "choice": "React", "reason": "團隊熟悉", "status": "PROPOSED"}],
            "risks": [{"id": "RISK-1", "description": "資料授權不足", "likelihood": "medium", "impact": "high", "mitigation": "上傳前檢查"}],
            "estimates": {"cost_range": "UNKNOWN", "duration_range": "3～6 個月", "basis": "無預算資料", "status": "INFERRED"},
            "decisions": [{"id": "DEC-1", "decision": f"採用{arch[0]}", "reason": "符合策略", "req_ids": ["REQ-001"]}],
        }


    def _proto_ux(self, user: str) -> dict:
        data = json.loads(re.search(r"<ux>\n(.*)\n</ux>", user, flags=re.S).group(1))
        data["design_tokens"]["style_notes"] = (data["design_tokens"].get("style_notes", "") + "（已依設計師指示修改）")
        return data

    def _proto_html(self, user: str) -> dict:
        ids = re.findall(r"([A-Z]\d*-UI-\d+)（", user)
        if self.proto_html:
            return {"html": self.proto_html, "hotspots": []}
        sections = "".join(f'<section data-screen="{i}"><h2>{i}</h2></section>' for i in ids)
        return {"html": f"<!DOCTYPE html><html><body><p>AI 產生的原型（示範資料）</p>{sections}</body></html>", "hotspots": []}


class ScriptedReview(ReviewPort):
    mode = "test_double"
    name = "審核測試替身"

    def __init__(self, script: dict[int, list[dict]] | None = None) -> None:
        # script[gate] = [{"decision": "approve", "score": 90, ...}, ...]；用完後重複最後一筆
        self.script = script or {1: [{"decision": "approve"}], 2: [{"decision": "approve", "score": 92}]}
        self.requests: list[ReviewRequest] = []
        self.counts = {1: 0, 2: 0}
        self.results: dict[str, ReviewResult] = {}
        self.hold = False

    def submit(self, request: ReviewRequest) -> ReviewSubmission:
        self.requests.append(request)
        return ReviewSubmission(request_id=request.request_id, status="submitted", detail="測試替身")

    def fetch_result(self, request_id: str) -> ReviewResult | None:
        if self.hold:
            return None
        if request_id in self.results:
            return self.results[request_id]
        req = next(r for r in self.requests if r.request_id == request_id)
        seq = self.script[req.gate]
        item = seq[min(self.counts[req.gate], len(seq) - 1)]
        self.counts[req.gate] += 1
        res = ReviewResult(request_id=request_id, gate=req.gate, reviewer_kind="test_double", reviewer="scripted",
                           is_test=True, **item)
        self.results[request_id] = res
        return res


class MemoryResearchInput(ResearchInputPort):
    mode = "test_double"
    name = "記憶體研究輸入（替代 Adapter）"

    def __init__(self, packages: list[ResearchPackage] | None = None) -> None:
        self.packages = list(packages or [])
        self.supplements: list[SupplementRequest] = []

    def list_packages(self) -> PackageListing:
        if not self.packages:
            return PackageListing(status="empty")
        return PackageListing(status="ok", packages=[
            PackageRef(package_id=p.message_id, project_id=p.project_id, task_id=p.task_id,
                       research_version=p.research_version) for p in self.packages])

    def load_package(self, ref: PackageRef) -> ResearchPackage:
        return next(p for p in self.packages if p.message_id == ref.package_id).model_copy(deep=True)

    def request_supplement(self, request: SupplementRequest) -> SupplementAck:
        self.supplements.append(request)
        return SupplementAck(request_id=request.request_id, status="sent", detail="已送替代研究端")


class MemoryOutput(DesignOutputPort):
    mode = "test_double"
    name = "記憶體設計輸出（替代 Adapter）"

    def __init__(self, accept_on_check: bool = True) -> None:
        self.published: list[PublishRequest] = []
        self.handoffs: list[HandoffPackage] = []
        self.accept_on_check = accept_on_check

    def publish(self, request: PublishRequest) -> PublishResult:
        self.published.append(request)
        return PublishResult(status="sent", location=f"memory://{request.task_id}/v{request.set_version}/{request.stage}",
                             files=sorted(request.documents))

    def handoff(self, package: HandoffPackage) -> HandoffResult:
        self.handoffs.append(package)
        return HandoffResult(handoff_id=package.handoff_id, status="pending_receipt", location="memory://handoff")

    def check_receipt(self, handoff_id: str) -> HandoffResult:
        if self.accept_on_check:
            return HandoffResult(handoff_id=handoff_id, status="accepted", receipt_id="RCPT-TEST")
        return HandoffResult(handoff_id=handoff_id, status="pending_receipt")


def confirm_select(wf, task_id: str, proposal_id: str, by: str = "tester"):
    """選定方案（帶二次確認碼）→ 產生互動原型。"""
    code = wf.confirmation_for_selection(task_id, proposal_id).code
    return wf.select(task_id, proposal_id, True, by, confirmation_code=code)


def select_and_handoff(wf, task_id: str, proposal_id: str, by: str = "tester"):
    """完整人工把關三步：選定（二次確認）→ 登錄原型（二次確認）→ 送交開發大師（二次確認）。"""
    confirm_select(wf, task_id, proposal_id, by)
    wf.prototype_confirm(task_id, True, by, wf.confirmation_for_prototype(task_id, "register").code)
    return wf.handoff(task_id, True, by, wf.confirmation_for_prototype(task_id, "handoff").code)
