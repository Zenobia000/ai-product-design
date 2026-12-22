"""暫時研究輸入 Adapter：從資料夾（預設 fake_researcher_agent/）讀取研究大師已處理的資料。

- 只讀，不改寫、不刪除、不新增上游任何檔案。
- 每個含 `research_manifest.json` 的資料夾（根目錄或第一層子資料夾）是一個研究包。
- 不產生任何研究內容；缺資料時回報，由核心等待。
- 補件請求在暫時模式只回報「已記錄、等待使用者放入新版本」，不寫入上游目錄。
"""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path

from pydantic import ValidationError

from design_master.ports import ResearchInputPort
from design_master.ports.contracts import (
    PackageListing,
    PackageRef,
    ResearchPackage,
    SourceDocument,
    StructuredResearch,
    SupplementAck,
    SupplementRequest,
)

log = logging.getLogger(__name__)

MANIFEST = "research_manifest.json"
TEXT_TYPES = {".md": "text/markdown", ".markdown": "text/markdown", ".txt": "text/plain",
              ".json": "application/json", ".csv": "text/csv"}


def _sensitivity(value, problems: list[str]) -> str:
    """manifest 的 sensitivity：exportable／sensitive／unknown；未填或無法辨識一律 unknown（只走地端）。"""
    if value in (None, ""):
        return "unknown"
    v = str(value).strip().lower()
    if v not in ("exportable", "sensitive", "unknown"):
        problems.append(f"manifest 的 sensitivity「{value}」無法辨識，視為 unknown（只走地端模型）")
        return "unknown"
    return v


class FolderInputAdapter(ResearchInputPort):
    mode = "temporary"
    name = "暫時研究輸入資料夾"

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def _package_dirs(self) -> list[Path]:
        dirs: list[Path] = []
        if (self.root / MANIFEST).is_file():
            dirs.append(self.root)
        for child in sorted(self.root.iterdir()):
            if child.is_dir() and (child / MANIFEST).is_file():
                dirs.append(child)
        return dirs

    def list_packages(self) -> PackageListing:
        if not self.root.exists():
            return PackageListing(status="empty", problems=[f"研究輸入資料夾不存在：{self.root}"])
        dirs = self._package_dirs()
        problems: list[str] = []
        if not dirs:
            loose = [p.name for p in self.root.iterdir() if not p.name.startswith(".")]
            if loose:
                problems.append(f"資料夾有 {len(loose)} 個檔案但沒有 {MANIFEST}，無法確認任務與研究版本（見 README）")
            return PackageListing(status="empty", problems=problems)
        refs: list[PackageRef] = []
        for d in dirs:
            try:
                m = json.loads((d / MANIFEST).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                problems.append(f"{d.name}/{MANIFEST} 無法解析：{exc}")
                continue
            refs.append(PackageRef(
                package_id=str(d.relative_to(self.root)) if d != self.root else ".",
                project_id=str(m.get("project_id", "")), task_id=str(m.get("task_id", "")),
                research_version=str(m.get("research_version", "")), location=str(d),
            ))
        return PackageListing(status="ok" if refs else "empty", packages=refs, problems=problems)

    def load_package(self, ref: PackageRef) -> ResearchPackage:
        d = self.root if ref.package_id == "." else self.root / ref.package_id
        problems: list[str] = []
        m = json.loads((d / MANIFEST).read_text(encoding="utf-8"))
        sources: list[SourceDocument] = []
        for i, s in enumerate(m.get("sources", []), 1):
            rel = s.get("file", "")
            path = (d / rel).resolve()
            sid = s.get("source_id") or f"SRC-{i:03d}"
            if not rel or not path.is_file() or d.resolve() not in path.parents:
                problems.append(f"來源 {sid} 的檔案不存在或不在研究包資料夾內：{rel}")
                continue
            if path.suffix.lower() not in TEXT_TYPES:
                problems.append(f"來源 {sid}（{rel}）格式 {path.suffix} 暫不支援，請研究大師提供 Markdown／文字／JSON")
                continue
            raw = path.read_bytes()
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                problems.append(f"來源 {sid}（{rel}）不是 UTF-8 文字")
                continue
            sources.append(SourceDocument(
                source_id=sid, title=s.get("title", path.stem), kind=s.get("kind", ""),
                location=f"{ref.package_id}/{rel}", sha256=hashlib.sha256(raw).hexdigest(),
                media_type=TEXT_TYPES[path.suffix.lower()], text=text,
            ))
        structured = None
        if m.get("structured_file"):
            sp = d / m["structured_file"]
            try:
                structured = StructuredResearch.model_validate_json(sp.read_text(encoding="utf-8"))
            except (OSError, ValidationError) as exc:
                problems.append(f"結構化研究檔 {m['structured_file']} 不符合 Schema：{str(exc)[:300]}")
        elif isinstance(m.get("structured"), dict):
            try:
                structured = StructuredResearch.model_validate(m["structured"])
            except ValidationError as exc:
                problems.append(f"manifest 內的 structured 不符合 Schema：{str(exc)[:300]}")
        return ResearchPackage(
            project_id=str(m.get("project_id", "")), task_id=str(m.get("task_id", "")),
            research_version=str(m.get("research_version", "")), produced_by=str(m.get("produced_by", "")),
            sources=sources, structured=structured, mapping_problems=problems,
            received_via=f"{self.name}（{ref.package_id}）", is_test=bool(m.get("is_test", False)),
            sensitivity=_sensitivity(m.get("sensitivity"), problems),
        )

    def request_supplement(self, request: SupplementRequest) -> SupplementAck:
        # 不寫入上游目錄；請求已由核心保存在 design_agent/storage
        return SupplementAck(
            request_id=request.request_id, status="recorded_waiting_manual",
            detail=f"暫時模式：請將研究大師的補充資料以新的 research_version 放入 {self.root}",
        )
