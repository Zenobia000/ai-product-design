"""持久化層：任務、版本、審核、選定方案與交接狀態都存於 design_agent/ 內。

與暫時交換目錄完全獨立；拆卸任何 Adapter 都不影響這裡的資料。
寫入採「先寫暫存檔再取代」，避免中斷時留下半個檔案。
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from design_master.core.models import CommonSpec, ProposalSet
from design_master.core.state import TaskRecord
from design_master.ports.contracts import ResearchPackage

M = TypeVar("M", bound=BaseModel)


def _safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name) or "_"


class Repository:
    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    # ---- 基本 I/O ----

    def _write(self, path: Path, data: str | bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        if isinstance(data, str):
            tmp.write_text(data, encoding="utf-8")
        else:
            tmp.write_bytes(data)
        os.replace(tmp, path)

    def _write_model(self, path: Path, model: BaseModel) -> None:
        self._write(path, model.model_dump_json(indent=2))

    def _read_model(self, path: Path, cls: type[M]) -> M | None:
        if not path.exists():
            return None
        return cls.model_validate_json(path.read_text(encoding="utf-8"))

    def task_dir(self, task_id: str) -> Path:
        return self.root / "tasks" / _safe(task_id)

    # ---- 任務 ----

    def save_task(self, task: TaskRecord) -> None:
        self._write_model(self.task_dir(task.task_id) / "task.json", task)

    def load_task(self, task_id: str) -> TaskRecord | None:
        return self._read_model(self.task_dir(task_id) / "task.json", TaskRecord)

    def list_tasks(self) -> list[str]:
        base = self.root / "tasks"
        if not base.exists():
            return []
        return sorted(p.name for p in base.iterdir() if (p / "task.json").exists())

    # ---- 研究包（上游原樣保存一份快照，不回寫上游）----

    def save_research(self, task_id: str, pkg: ResearchPackage) -> None:
        path = self.task_dir(task_id) / "research" / f"{_safe(pkg.research_version)}.json"
        self._write_model(path, pkg)

    def load_research(self, task_id: str, research_version: str) -> ResearchPackage | None:
        path = self.task_dir(task_id) / "research" / f"{_safe(research_version)}.json"
        return self._read_model(path, ResearchPackage)

    # ---- 共同規格 ----

    def save_spec(self, spec: CommonSpec) -> None:
        self._write_model(self.task_dir(spec.task_id) / "spec" / f"v{spec.spec_version}.json", spec)

    def load_spec(self, task_id: str, version: int) -> CommonSpec | None:
        return self._read_model(self.task_dir(task_id) / "spec" / f"v{version}.json", CommonSpec)

    # ---- 方案組 ----

    def save_set(self, pset: ProposalSet) -> None:
        self._write_model(self.task_dir(pset.task_id) / "proposals" / f"set_v{pset.set_version}.json", pset)

    def load_set(self, task_id: str, version: int) -> ProposalSet | None:
        return self._read_model(
            self.task_dir(task_id) / "proposals" / f"set_v{version}.json", ProposalSet
        )

    # ---- 生成中間結果（中斷恢復用）----

    def stage_cache_path(self, task_id: str, key: str) -> Path:
        return self.task_dir(task_id) / "generation_cache" / f"{_safe(key)}.json"

    def save_stage(self, task_id: str, key: str, data: dict) -> None:
        self._write(self.stage_cache_path(task_id, key), json.dumps(data, ensure_ascii=False, indent=2))

    def load_stage(self, task_id: str, key: str) -> dict | None:
        path = self.stage_cache_path(task_id, key)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    # ---- 渲染文件快照、選定方案暫存 ----

    def save_documents(self, task_id: str, subdir: str, documents: dict[str, bytes]) -> Path:
        base = self.task_dir(task_id) / subdir
        for name, content in documents.items():
            self._write(base / name, content)
        return base

    def save_json(self, task_id: str, relpath: str, data: dict) -> Path:
        path = self.task_dir(task_id) / relpath
        self._write(path, json.dumps(data, ensure_ascii=False, indent=2))
        return path
