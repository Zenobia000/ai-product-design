"""依成本選模型：機敏走地端、其他走雲端；簡單任務用便宜模型，難的用強模型。"""
import os
from dataclasses import dataclass

from ...config import settings
from .schemas import DataLevel, Route, TaskSpec, Tier

#: 依（路由, 等級）選模型。名稱沿用 LiteLLM／OpenAI 相容的寫法，之後換成 LiteLLM 也能直接用。
#: 便宜的雲端模型沿用 LLM_MODEL／CLOUD_MODEL；只填了課程 .env 的 LOCAL_MODEL 時，地端兩個等級都用它。
MODELS: dict[tuple[str, str], str] = {
    ("cloud", "cheap"): os.getenv("ORCH_CLOUD_CHEAP_MODEL") or settings.LLM_MODEL,
    ("cloud", "strong"): os.getenv("ORCH_CLOUD_STRONG_MODEL") or "gpt-4o",
    ("local", "cheap"): os.getenv("ORCH_LOCAL_CHEAP_MODEL") or settings.LOCAL_MODEL or "qwen2.5:7b",
    ("local", "strong"): os.getenv("ORCH_LOCAL_STRONG_MODEL") or settings.LOCAL_MODEL or "qwen2.5:32b",
}

@dataclass(frozen=True)
class ModelChoice:
    """#0 替一次派工選好的模型：走哪條路由、哪個等級、哪個模型。"""
    route: Route
    tier: Tier
    model: str

    @property
    def billable(self) -> bool:
        """只有雲端呼叫會計費（地端不計入預算）。"""
        return self.route == "cloud"

def select_model(spec: TaskSpec, level: DataLevel) -> ModelChoice:
    """機敏走地端、其他走雲端；簡單任務用便宜模型，難的用強模型。"""
    route: Route = "local" if level == "sensitive" else "cloud"
    tier: Tier = "strong" if spec.complexity == "complex" else "cheap"
    return ModelChoice(route, tier, MODELS[(route, tier)])
