"""資料分級與任務路由：決定資料等級，並依路由把呼叫送到地端或雲端模型（目前尚未串接，見 ModelGateway）。

規則（對照 Notion「分工」頁）：
  - 機敏資料（未公開原型、可辨識個人的內容）只走地端模型；分級不明當作機敏。
  - 地端失敗時絕不改送雲端，由研究員重試或人工處理。
"""
import json
from dataclasses import dataclass
from typing import Optional

from ...pipeline.redact import redact
from .budget import estimate_tokens
from .model_selector import ModelChoice
from .schemas import DataLevel, TaskSpec

def _known_level(value: Optional[str]) -> Optional[DataLevel]:
    if value == "public" or value == "internal" or value == "sensitive":
        return value
    return None

def classify(declared: Optional[str], *texts: str) -> DataLevel:
    """專案的資料等級。沒標（分級不明）或內容含可辨識個人的資料時，一律當作機敏。"""
    if any(redact(text)[1] for text in texts if text):
        return "sensitive"
    return _known_level(declared) or "sensitive"

def data_level_for(run_level: Optional[str], spec: TaskSpec) -> DataLevel:
    """單一任務的資料等級：未公開原型與受測者資料一律是機敏。"""
    if spec.data in ("prototype", "human_data"):
        return "sensitive"
    return _known_level(run_level) or "sensitive"

class ModelGateway:
    """依 ModelChoice 呼叫模型。回傳 None 代表 fake 模式，呼叫端改用示範資料。

    ⚠️ 目前尚未串接大語言模型：llm 套件搬移後的位置還沒確定，所以這裡一律回傳 None，
    整條流程都跑示範資料（mock_agents.py），不會呼叫任何地端或雲端模型。
    串接方式見 README「串接大語言模型」。

    串接後的規則不變：地端路由絕不改送雲端；機敏資料沒有地端端點時丟 LocalModelUnavailable。
    """

    def chat_json(self, choice: ModelChoice, system: str, payload: dict) -> Optional[dict]:
        """用選好的模型呼叫並回傳 JSON；目前尚未串接，一律回 None（fake 模式）。"""
        return None

@dataclass
class AgentContext:
    """交給各 Agent 實作的上下文。實作只讀 state，回傳 dict，不要直接改 state。

    呼叫模型一律透過 ``ask``：會用 #0 依資料等級與成本選好的路由和模型，並自動記錄用量。
    """
    run_id: str
    task: str
    state: dict
    choice: ModelChoice
    gateway: ModelGateway
    generator: str = "mock"
    input_tokens: int = 0
    output_tokens: int = 0

    def ask(self, system: str, payload: dict) -> Optional[dict]:
        """用 #0 選好的模型呼叫；fake 模式回 None。用量會自動記下來。"""
        result = self.gateway.chat_json(self.choice, system, payload)
        if result is not None:
            self.generator = self.choice.model
            self.input_tokens += estimate_tokens(system + json.dumps(payload, ensure_ascii=False))
            self.output_tokens += estimate_tokens(json.dumps(result, ensure_ascii=False))
        return result
