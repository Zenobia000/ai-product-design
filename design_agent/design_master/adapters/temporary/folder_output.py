"""暫時設計輸出 Adapter：把文件寫入資料夾（預設 temporary_output_place/）。

- 只寫入，不讀取研究輸入目錄。
- 版本分資料夾：<root>/<task>/set_v<n>/<階段>/，不覆蓋其他版本。
- 交接只把 Approved_Design.md 放到 <root>/<task>/approved/<selection>/；
  暫時模式沒有開發大師接收確認，狀態一律為 pending_receipt，不會回報交接成功。
- 不做任何批准判斷。
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from design_master.ports import DesignOutputPort
from design_master.ports.contracts import HandoffPackage, HandoffResult, PublishRequest, PublishResult

STAGE_DIRS = {"internal_draft": "01_internal_draft", "for_selection": "02_for_selection", "prototype": "03_prototype"}


def _safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name) or "_"


class FolderOutputAdapter(DesignOutputPort):
    mode = "temporary"
    name = "暫時設計輸出資料夾"

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def _task_dir(self, task_id: str, is_test: bool) -> Path:
        return self.root / ((("TEST_" if is_test else "") + _safe(task_id)))

    @staticmethod
    def _write(path: Path, data: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)

    def publish(self, request: PublishRequest) -> PublishResult:
        base = self._task_dir(request.task_id, request.is_test) / f"set_v{request.set_version}" / STAGE_DIRS[request.stage]
        for name, content in request.documents.items():
            self._write(base / name, content)
        status = {
            "stage": request.stage, "status_label": request.status_label, "set_version": request.set_version,
            "is_test": request.is_test, "files": sorted(request.documents),
        }
        self._write(base / "STATUS.json", json.dumps(status, ensure_ascii=False, indent=2).encode("utf-8"))
        return PublishResult(status="written", location=str(base), files=sorted(request.documents))

    def handoff(self, package: HandoffPackage) -> HandoffResult:
        base = self._task_dir(package.task_id, package.is_test) / "approved" / _safe(package.selection_id)
        for name, content in package.documents.items():
            self._write(base / name, content)
        meta = package.model_dump(mode="json", exclude={"documents"})
        meta["receipt"] = "暫時模式：開發大師尚未確認接收"
        self._write(base / "handoff.json", json.dumps(meta, ensure_ascii=False, indent=2).encode("utf-8"))
        return HandoffResult(handoff_id=package.handoff_id, status="pending_receipt", location=str(base),
                             detail="檔案已放到暫時輸出目錄；開發大師尚未確認接收")

    def check_receipt(self, handoff_id: str) -> HandoffResult:
        return HandoffResult(handoff_id=handoff_id, status="pending_receipt",
                             detail="暫時模式沒有開發大師接收確認機制，維持待交接")
