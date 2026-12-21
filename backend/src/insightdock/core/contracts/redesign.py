"""改版方案（ADR-004 附錄 A.5 RedesignProposal，REDS-1）。

`status` 不儲存：讀取時取該版本最新一筆 approval 決策推算（待核可／已核可／已退回，T38）。
AI 草擬（RedesignDraft）是另一個物件，設計師採用後才另建 Proposal，不在這裡。
"""

from __future__ import annotations

from typing import ClassVar

from pydantic import Field, model_validator

from .envelope import Envelope, Ref


class RedesignProposal(Envelope):
    object_kind: ClassVar[str] = "redesign_proposal"

    issue_ref: Ref  # 針對的問題（提交當下須判定為支持）
    evidence_ids: list[Ref] = Field(min_length=1)  # 問題的真人證據
    change_summary: str = Field(min_length=1)  # 改動內容
    expected_improvement: str = Field(min_length=1)  # 預期改善
    new_prototype_version_ref: Ref  # 新版原型

    @model_validator(mode="after")
    def _human_submits_with_content(self) -> RedesignProposal:
        if self.created_by.startswith("module:"):
            raise ValueError("改版方案只能由設計師（人）提交，不得是 module:*")
        if not self.change_summary.strip() or not self.expected_improvement.strip():
            raise ValueError("改動內容與預期改善不得為空白")
        return self
