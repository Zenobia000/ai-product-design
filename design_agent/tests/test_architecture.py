"""架構約束：核心不依賴 Adapter；暫時 Adapter 互不依賴；所有實作在 design_agent/ 內（TMP-01）。"""

from __future__ import annotations

import ast
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
PKG = PROJECT / "design_master"


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
    return out


def test_core_ports_renderers_prompts_never_import_adapters():
    for sub in ("core", "ports", "renderers", "prompts"):
        for f in (PKG / sub).rglob("*.py"):
            bad = [m for m in _imports(f) if m.startswith("design_master.adapters")]
            assert not bad, f"{f} 不得 import Adapter：{bad}"


def test_core_has_no_hardcoded_exchange_dirs():
    for sub in ("core", "ports", "renderers", "prompts"):
        for f in (PKG / sub).rglob("*"):
            if f.suffix in (".py", ".md"):
                text = f.read_text(encoding="utf-8")
                assert "fake_researcher_agent" not in text, f
                assert "temporary_output_place" not in text, f


def test_temporary_adapters_do_not_depend_on_each_other():
    inp = _imports(PKG / "adapters" / "temporary" / "folder_input.py")
    out = _imports(PKG / "adapters" / "temporary" / "folder_output.py")
    assert not any("folder_output" in m for m in inp)
    assert not any("folder_input" in m for m in out)


def test_only_bootstrap_references_adapter_classes():
    for f in PKG.rglob("*.py"):
        if "adapters" in f.parts or f.name in ("bootstrap.py",):
            continue
        text = f.read_text(encoding="utf-8")
        for cls in ("FolderInputAdapter", "FolderOutputAdapter", "HumanProxyReviewAdapter"):
            assert cls not in text, f"{f} 直接引用 {cls}"


def test_tmp01_everything_inside_design_agent():
    assert PROJECT.name == "design_agent"
    assert not (PROJECT / "design_agent").exists(), "不得建立巢狀 design_agent/design_agent"
    for required in ("README.md", ".env.example", "requirements.txt", "main.py", "Temporary_Integration.md",
                     "design_master", "tests", "config/adapters.json"):
        assert (PROJECT / required).exists(), required
    workspace = PROJECT.parent
    # 交換目錄裡沒有任何程式碼（未建立其他自主 Agent）
    for d in ("fake_researcher_agent", "temporary_output_place"):
        p = workspace / d
        if p.exists():
            assert not list(p.rglob("*.py")), f"{d} 內不應有程式"
