"""測試共用夾具。所有測試都在 pytest 的暫存工作區執行，不讀寫真實交換目錄（TMP 驗收另有唯讀檢查）。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from design_master.bootstrap import assemble  # noqa: E402
from design_master.config import load_settings  # noqa: E402
from tests.doubles import MockLLM, ScriptedReview  # noqa: E402

# ---------------------------------------------------------------------------
# 檔案存取監看（驗證停用的 Adapter 不再讀寫暫時目錄）
# ---------------------------------------------------------------------------

_WATCH: dict = {"on": False, "dirs": [], "hits": []}


def _audit(event: str, args: tuple) -> None:
    if not _WATCH["on"] or event not in ("open", "os.listdir", "os.scandir", "os.mkdir", "os.remove", "os.rename", "os.replace"):
        return
    path = args[0] if args else None
    if isinstance(path, (str, Path)):
        p = str(Path(path).resolve()) if path else ""
        for d in _WATCH["dirs"]:
            if p.startswith(d):
                _WATCH["hits"].append((event, p))


sys.addaudithook(_audit)


@pytest.fixture
def fs_watch():
    class Watch:
        def start(self, *dirs: Path) -> None:
            _WATCH["dirs"] = [str(Path(d).resolve()) for d in dirs]
            _WATCH["hits"] = []
            _WATCH["on"] = True

        def stop(self) -> list:
            _WATCH["on"] = False
            return list(_WATCH["hits"])

    w = Watch()
    yield w
    _WATCH["on"] = False


# ---------------------------------------------------------------------------
# 隔離工作區
# ---------------------------------------------------------------------------


@pytest.fixture
def ws(tmp_path: Path):
    d = {
        "root": tmp_path,
        "input": tmp_path / "fake_researcher_agent",
        "output": tmp_path / "temporary_output_place",
        "storage": tmp_path / "design_agent_storage",
    }
    d["input"].mkdir()
    d["output"].mkdir()
    return d


def make_settings(ws, **over):
    base = dict(research_input_dir=ws["input"], design_output_dir=ws["output"], storage_dir=ws["storage"],
                llm_api_key="", min_diversity=0.35)
    base.update(over)
    return load_settings(env_file=ws["root"] / "no.env", overrides=base)


STRUCTURED = {
    "product_goals": [{"text": "縮短研究到交付時間", "status": "CONFIRMED", "source_ids": ["SRC-001"]}],
    "target_users": [{"text": "UX 研究員", "status": "CONFIRMED", "source_ids": ["SRC-001"]}],
    "business_requirements": [
        {"text": "研究員可匯入訪談逐字稿並標記片段", "priority": "must", "status": "CONFIRMED", "source_ids": ["SRC-001"]},
        {"text": "PM 可核可改版方向與驗收條件", "priority": "must", "status": "CONFIRMED", "source_ids": ["SRC-001"]},
        {"text": "可匯出研究摘要", "priority": "should", "status": "INFERRED", "source_ids": ["SRC-001"]},
    ],
    "features": {"forbidden": [{"text": "自動招募受訪者", "keywords": ["招募"], "status": "CONFIRMED", "source_ids": ["SRC-001"]}]},
    "constraints": [
        {"text": "只能處理已授權的錄音與逐字稿", "category": "legal", "hard": True, "status": "CONFIRMED", "source_ids": ["SRC-001"]},
        {"text": "以網頁版為主", "category": "platform", "hard": True, "status": "CONFIRMED", "source_ids": ["SRC-001"]},
    ],
    "glossary": [{"term": "逐字稿", "english": "Transcript", "definition": "訪談文字紀錄", "source_ids": ["SRC-001"]}],
}


def make_package(input_dir: Path, task_id="T-001", version="R1", structured=True, folder=None, **manifest_extra) -> Path:
    """最小格式測試資料（is_test=true）。不是研究成果，只用來驗證 Schema 與流程。"""
    d = input_dir / (folder or f"{task_id}_{version}")
    d.mkdir(parents=True, exist_ok=True)
    (d / "brief.md").write_text("# 測試用研究摘要\n\n這是格式測試資料，不是真實研究。", encoding="utf-8")
    manifest = {
        "schema_version": "1.0", "project_id": "P-TEST", "task_id": task_id, "research_version": version,
        "produced_by": "research_master", "is_test": True,
        "sources": [{"source_id": "SRC-001", "file": "brief.md", "title": "測試摘要", "kind": "brief"}],
    }
    if structured:
        (d / "structured.json").write_text(json.dumps(STRUCTURED, ensure_ascii=False), encoding="utf-8")
        manifest["structured_file"] = "structured.json"
    manifest.update(manifest_extra)
    (d / "research_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return d


@pytest.fixture
def build(ws):
    def _build(review=None, llm=None, pdf=True, **kw):
        settings = make_settings(ws)
        review = review or ScriptedReview()
        llm = llm or MockLLM()
        asm = assemble(settings, review=review, llm=llm, pdf_renderer="auto" if pdf else None, **kw)
        return asm
    return _build


def drive_to_selection(asm, task="T-001"):
    """跑到可供使用者選擇（測試替身審核自動通過）。"""
    rep = asm.workflow.run(task)
    return rep
