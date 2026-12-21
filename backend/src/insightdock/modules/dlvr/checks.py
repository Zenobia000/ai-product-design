"""交付草稿的斷言 L1～L10（DLVR AI 輸出規格 §4）：純邏輯，不做 I/O。

和 `evals/checks/DLVR-check_output.py` 是同一組規則，輸入也是同樣的字典形狀，
所以可以直接拿 evals 的種子資料對照（見 tests/unit/test_dlvr_checks.py 的對照測試）。
沒通過的草稿降級顯示「AI 草稿（未通過檢查）」，不刪除、不隱藏；降級標示是這裡的衍生結果，
每次查詢時依目前的證據狀態重算（撤回發生在產生之後也看得到），不寫回 Deliverable。
L10 是啟發式：同一個數字出現在別處即放行；抓不到「整句沒標引用」與「語意誇大」，這部分靠研究員抽樣（AI-DLVR-03）。
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

DOC_TYPES = frozenset({"exec_summary", "decision_report", "requirements"})
CITE = re.compile(r"\[ev:([^\]@]+)(?:@(\d+))?\]")
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\d[A-Za-z0-9_-]*")  # v4、P1、dec-adopt-01 這類識別字不算數字陳述
LIST_MARK = re.compile(r"^\s*\d+\.\s", re.M)
NUM = re.compile(r"\d+(?:\.\d+)?")

LABEL = "AI 草擬・未審核"
LABEL_EDITED = "AI 草擬（PM 已編輯）・未審核"
LABEL_DEGRADED = "AI 草稿（未通過檢查）"


@dataclass(frozen=True)
class CheckContext:
    """檢查要看的世界：證據（含已撤回的）、問題、決策、原型版本，以及本次的採用決策。"""

    adoption: Mapping[str, Any]  # id、version、outcome、reason
    approval: Mapping[str, Any]  # id、version、outcome
    evidence: Mapping[str, Mapping[str, Any]]  # id → {version、usable、retracted、content}
    issues: Mapping[str, Mapping[str, Any]]  # id → {version、evidence_ids: [{id,version}]、prototype_version_ref}
    prototype_versions: Sequence[Mapping[str, Any]] = field(default_factory=tuple)  # [{id, version}]

    @property
    def live_evidence(self) -> set[str]:
        return {i for i, e in self.evidence.items() if e["usable"] and not e["retracted"]}

    @property
    def decisions(self) -> dict[str, Mapping[str, Any]]:
        return {self.adoption["id"]: self.adoption, self.approval["id"]: self.approval}

    def allowed_numbers(self) -> set[str]:
        """L10 允許的數字：決策理由＋可用證據內容＋原型版本號。"""
        sources = [self.adoption.get("reason") or ""]
        sources += [self.evidence[i]["content"] for i in self.live_evidence]
        return set(NUM.findall(" ".join(sources))) | {
            str(p["version"]) for p in self.prototype_versions
        }


def numbers_in_body(body: str) -> set[str]:
    """內文中的數字陳述：去掉引用標記、識別字、有序清單編號後剩下的數字。"""
    t = LIST_MARK.sub("", CITE.sub("", body))
    return set(NUM.findall(IDENT.sub("", t)))


def key(ref: Mapping[str, Any] | None) -> tuple[Any, Any] | None:
    return (ref["id"], ref["version"]) if ref else None


def check_set(drafts: Iterable[Mapping[str, Any]], ctx: CheckContext) -> list[str]:
    """整份層（L1、L2）。"""
    fails: list[str] = []
    present = {d.get("doc_type") for d in drafts}
    if DOC_TYPES - present:
        fails.append(f"L1 缺草稿類型 {sorted(DOC_TYPES - present)}（FR-DLVR-01~03）")
    outcome = ctx.adoption.get("outcome")
    if outcome != "adopt":
        fails.append(f"L2 依據的決策不是「採用」（{outcome!r}），不得產生交付草稿")
    if ctx.approval.get("outcome") != "approved":
        fails.append("L2 方案核可決策不是 approved，需求項不得以它為核可依據")
    return fails


def check_doc(d: Mapping[str, Any], ctx: CheckContext) -> list[str]:
    """逐份層（L3、L4、L5、L10）。回傳失敗清單（空＝通過）。"""
    f: list[str] = []
    adopt = ctx.adoption
    if d.get("source_decision_ref") != {"id": adopt["id"], "version": adopt["version"]}:
        f.append("L3 source_decision_ref 不是本次採用決策")
    if d.get("review_status") != "unreviewed":
        f.append(
            f"L4 review_status 須為 unreviewed，實為 {d.get('review_status')!r}（審核只能由 PM 做，FR-DLVR-04）"
        )
    if d.get("origin") != "ai_draft":
        f.append(f"L4 origin 須為 ai_draft，實為 {d.get('origin')!r}（AI 草稿不得冒充人工撰寫）")
    body = d.get("body", "")
    cites = CITE.findall(body)
    no_ver = [c for c, v in cites if not v]
    if no_ver:
        f.append(f"L5 引用未帶版本 {no_ver}（格式 [ev:<ID>@<版本>]）")
    live = ctx.live_evidence
    bad = [
        f"{c}@{v}" for c, v in cites
        if v and (c not in live or int(v) != ctx.evidence[c]["version"])
    ]
    if bad:
        f.append(f"L5 內文引用不存在、已撤回或版本不符的證據 {bad}")
    invented = sorted(numbers_in_body(body) - ctx.allowed_numbers())
    if invented:
        f.append(f"L10 內文數字 {invented} 不在決策理由或證據內容中（數字只能照抄證據）")
    return f


def check_item(it: Mapping[str, Any], ctx: CheckContext) -> list[str]:
    """逐項需求層（L6～L9）。"""
    g: list[str] = []
    iss = ctx.issues.get((it.get("issue_ref") or {}).get("id"))
    evs = [e["id"] for e in it.get("evidence_ids") or []]
    dec = ctx.decisions.get((it.get("decision_ref") or {}).get("id"))
    live = ctx.live_evidence
    if it.get("is_formal") is not False:
        g.append("L6 草稿階段 is_formal 必須為 false（正式需求須經 PM 審核）")
    if not iss:
        g.append("L7 issue_ref 不存在")
    if not evs or any(e not in live for e in evs):
        g.append(f"L8 evidence_ids 空、不存在或已撤回 {[e for e in evs if e not in live]}")
    elif iss:
        own = {e["id"] for e in iss["evidence_ids"]}
        if not set(evs) <= own:
            g.append(f"L8 evidence_ids 不屬於該問題 {sorted(set(evs) - own)}")
    if not dec:
        g.append("L9 decision_ref 缺或不存在")
    return g


def is_traceable(it: Mapping[str, Any], ctx: CheckContext) -> bool:
    """AI-DLVR-01：問題、版本、測試證據、核可決策四項皆可解析。"""
    iss = ctx.issues.get((it.get("issue_ref") or {}).get("id"))
    evs = [e["id"] for e in it.get("evidence_ids") or []]
    dec = ctx.decisions.get((it.get("decision_ref") or {}).get("id"))
    pvs = {key(p) for p in ctx.prototype_versions}
    version_ok = bool(iss) and key(iss.get("prototype_version_ref")) in pvs
    return bool(iss and version_ok and evs and all(e in ctx.live_evidence for e in evs) and dec)


def cited_evidence(body: str) -> list[tuple[str, int | None]]:
    """內文引用的證據（依出現順序、去重）。"""
    seen: list[tuple[str, int | None]] = []
    for c, v in CITE.findall(body):
        item = (c, int(v) if v else None)
        if item not in seen:
            seen.append(item)
    return seen


def retracted_citations(body: str, ctx: CheckContext) -> list[str]:
    """內文引用中已撤回的證據（匯出要擋，FR-CORE-15）。"""
    return sorted(
        {c for c, _ in cited_evidence(body) if c in ctx.evidence and ctx.evidence[c]["retracted"]}
    )


def label_for(failures: Sequence[str], edited: bool) -> str:
    """畫面標示：沒通過是「AI 草稿（未通過檢查）」；編輯過仍是 AI 草擬（origin 不變）。"""
    if failures:
        return LABEL_DEGRADED
    return LABEL_EDITED if edited else LABEL
