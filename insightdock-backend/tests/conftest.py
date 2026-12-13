import os
import sys
from pathlib import Path

# 測試一律用假模型、不驗證登入，暫存檔放在測試資料夾
os.environ.update(USE_FAKE_TRANSCRIBE="true", USE_FAKE_DIARIZE="true", LLM_PROVIDER="fake",
                  AUTH_DISABLED="true", USE_CKIP_NER="false", MUTE_AUDIO="false")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from llm import LLMError, LLMProvider, set_llm  # noqa: E402


class StubLLM(LLMProvider):
    """測試用的假模型：回傳指定的 dict，或丟出 LLMError；並記下收到的 prompt。"""
    name = "stub"

    def __init__(self, reply=None, error: str = ""):
        self.reply, self.error, self.calls = reply, error, []

    def chat_json(self, system, user, *, temperature=0.2):
        self.calls.append({"system": system, "user": user})
        if self.error:
            raise LLMError(self.error)
        return self.reply


@pytest.fixture(autouse=True)
def _reset_llm():
    """每個測試結束後還原成依設定建立的 provider，避免互相影響。"""
    yield
    set_llm(None)
