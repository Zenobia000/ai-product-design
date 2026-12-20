"""真實 LLM 隔離測試（預設略過）：DM_LIVE_LLM=1 時以本機 Ollama 跑一次完整三方案生成。

使用最小格式測試資料（is_test=true）與測試替身審核，結果只證明「此模型能依協議產出合格結構」，
不是正式研究成果、正式審核或正式方案。輸出寫在 pytest 暫存目錄。
"""

from __future__ import annotations

import os

import pytest

from design_master.bootstrap import assemble, build_llm
from design_master.core.state import State
from tests.conftest import make_package, make_settings
from tests.doubles import ScriptedReview

pytestmark = pytest.mark.skipif(os.environ.get("DM_LIVE_LLM") != "1", reason="設定 DM_LIVE_LLM=1 才執行真實 LLM 測試")


def test_live_generation_with_local_ollama(ws, capsys):
    make_package(ws["input"])
    settings = make_settings(ws, llm_provider="ollama", llm_base_url=os.environ.get("LLM_BASE_URL", "http://localhost:11434"),
                             llm_model=os.environ.get("LLM_MODEL", "qwen3.5:9b"))
    llm = build_llm(settings, settings.adapter_registry())
    asm = assemble(settings, review=ScriptedReview(), llm=llm, progress=lambda m: print(f"… {m}", flush=True))
    rep = asm.workflow.run("T-001", max_steps=10)
    t = asm.repo.load_task("T-001")
    print("\n".join(rep.messages))
    print("最後錯誤：", t.last_error)
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value, t.last_error
    pdf = next(ws["output"].rglob("02_for_selection/Product_Design_Proposals.pdf"))
    assert pdf.stat().st_size > 20_000
