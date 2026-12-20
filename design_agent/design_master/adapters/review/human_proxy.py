"""人工暫代管理大師審核 Adapter（HONG 2026-12-20 決定）。

管理大師 Agent 完成前，由使用者用 CLI 輸入第一道／第二道審核結果。
產出的 ReviewResult 與正式管理大師完全同一契約，只是 reviewer_kind = "human_proxy"，
文件上一律標示「人工暫代管理大師審核」。換成正式管理大師時，只需改設定 REVIEW_MODE=formal
並提供實作 ReviewPort 的正式 Adapter，核心不需修改。

請求與結果存在 design_agent/storage/review_proxy/（不是交換目錄）。
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from design_master.ports import ReviewPort
from design_master.ports.contracts import ReviewRequest, ReviewResult, ReviewSubmission


class HumanProxyReviewAdapter(ReviewPort):
    mode = "human_proxy"
    name = "人工暫代管理大師審核"

    def __init__(self, root: Path, reviewer_name: str = "human-proxy") -> None:
        self.root = Path(root)
        self.reviewer_name = reviewer_name
        (self.root / "requests").mkdir(parents=True, exist_ok=True)
        (self.root / "results").mkdir(parents=True, exist_ok=True)

    def _write(self, path: Path, text: str) -> None:
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)

    def submit(self, request: ReviewRequest) -> ReviewSubmission:
        self._write(self.root / "requests" / f"{request.request_id}.json", request.model_dump_json(indent=2))
        self._write(self.root / "requests" / f"{request.request_id}.md", request.summary_markdown)
        hint = (f"請審閱後執行：python main.py review --request {request.request_id} "
                f"--decision approve|reject" + (" --score <0-100>" if request.gate == 2 else ""))
        return ReviewSubmission(request_id=request.request_id, status="submitted", detail=hint)

    def fetch_result(self, request_id: str) -> ReviewResult | None:
        path = self.root / "results" / f"{request_id}.json"
        if not path.exists():
            return None
        return ReviewResult.model_validate_json(path.read_text(encoding="utf-8"))

    # ---- CLI 專用 ----

    def pending(self) -> list[ReviewRequest]:
        out = []
        for p in sorted((self.root / "requests").glob("*.json")):
            if not (self.root / "results" / p.name).exists():
                out.append(ReviewRequest.model_validate_json(p.read_text(encoding="utf-8")))
        return out

    def load_request(self, request_id: str) -> ReviewRequest:
        return ReviewRequest.model_validate_json((self.root / "requests" / f"{request_id}.json").read_text(encoding="utf-8"))

    def record_decision(
        self,
        request_id: str,
        decision: str,
        score: float | None = None,
        critical_issues: list[str] | None = None,
        revision_instructions: list[str] | None = None,
        supplement_requests: list[str] | None = None,
        comments: str = "",
        reviewer: str | None = None,
    ) -> ReviewResult:
        req = self.load_request(request_id)
        if (self.root / "results" / f"{request_id}.json").exists():
            raise ValueError(f"審核請求 {request_id} 已有結果，不能重複審核")
        result = ReviewResult(
            request_id=request_id, gate=req.gate, decision=decision,  # type: ignore[arg-type]
            score=score, critical_issues=critical_issues or [], revision_instructions=revision_instructions or [],
            supplement_requests=supplement_requests or [], comments=comments,
            reviewer_kind="human_proxy", reviewer=reviewer or self.reviewer_name, is_test=req.is_test,
        )
        self._write(self.root / "results" / f"{request_id}.json", result.model_dump_json(indent=2))
        return result
