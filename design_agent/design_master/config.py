"""設定：預設值 ← .env ← 環境變數。路徑一律從專案根目錄（design_agent/）解析，不依賴終端機目前目錄。"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

from dotenv import dotenv_values

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _resolve(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else (PROJECT_ROOT / p).resolve()


def _bool(v: str) -> bool:
    return str(v).strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    research_input_mode: str = "temporary"
    research_input_dir: Path = field(default_factory=lambda: _resolve("../fake_researcher_agent"))
    design_output_mode: str = "temporary"
    design_output_dir: Path = field(default_factory=lambda: _resolve("../temporary_output_place"))
    review_mode: str = "human_proxy"
    storage_dir: Path = field(default_factory=lambda: _resolve("storage"))
    adapters_file: Path = field(default_factory=lambda: _resolve("config/adapters.json"))

    llm_provider: str = "ollama"
    llm_base_url: str = "http://localhost:11434"
    llm_model: str = "qwen3.5:9b"
    llm_api_key: str = ""
    llm_temperature: float = 0.6
    llm_max_output_tokens: int = 8192
    llm_timeout_seconds: float = 900
    llm_retry_limit: int = 3
    llm_token_budget: int = 2_000_000
    llm_num_ctx: int = 32768
    llm_think: bool = False
    llm_structured: str = "json_schema"

    # 雲端模型（只有資料分級為 exportable 時使用；預設停用）
    llm_cloud_provider: str = "disabled"
    llm_cloud_model: str = "claude-opus-5-5"
    llm_cloud_api_key: str = ""
    llm_cloud_max_output_tokens: int = 16000
    llm_cloud_effort: str = "medium"

    # 互動原型（docs PROT）
    prototype_generator: str = "template"  # template：程式依 AI 設計的畫面排版；llm：由模型直接寫 HTML
    prototype_max_rounds: int = 2  # H1～H4 不過時自動重產上限（docs 待確認，此為假設值）
    heartbeat_seconds: float = 15.0
    stall_tolerance_seconds: float = 45.0  # 15 秒 × 3（docs ADR-006 假設值）

    gate2_threshold: float = 85.0
    min_diversity: float = 0.35
    repair_rounds: int = 2

    pdf_font_path: str = ""
    pdf_bold_font_path: str = ""
    user_name: str = "使用者"
    reviewer_name: str = "人工暫代審核者"

    def redacted(self) -> dict:
        d = {k: (str(v) if isinstance(v, Path) else v) for k, v in asdict(self).items()}
        for k in ("llm_api_key", "llm_cloud_api_key"):
            if d.get(k):
                d[k] = "***（已設定）"
        return d

    def adapter_registry(self) -> dict[str, dict[str, str]]:
        data = json.loads(self.adapters_file.read_text(encoding="utf-8"))
        return {k: v for k, v in data.items() if not k.startswith("_")}


ENV_MAP = {
    "RESEARCH_INPUT_MODE": ("research_input_mode", str),
    "RESEARCH_INPUT_DIR": ("research_input_dir", _resolve),
    "DESIGN_OUTPUT_MODE": ("design_output_mode", str),
    "DESIGN_OUTPUT_DIR": ("design_output_dir", _resolve),
    "REVIEW_MODE": ("review_mode", str),
    "STORAGE_DIR": ("storage_dir", _resolve),
    "ADAPTERS_FILE": ("adapters_file", _resolve),
    "LLM_PROVIDER": ("llm_provider", str),
    "LLM_BASE_URL": ("llm_base_url", str),
    "LLM_MODEL": ("llm_model", str),
    "LLM_API_KEY": ("llm_api_key", str),
    "LLM_TEMPERATURE": ("llm_temperature", float),
    "LLM_MAX_OUTPUT_TOKENS": ("llm_max_output_tokens", int),
    "LLM_TIMEOUT_SECONDS": ("llm_timeout_seconds", float),
    "LLM_RETRY_LIMIT": ("llm_retry_limit", int),
    "LLM_TOKEN_BUDGET": ("llm_token_budget", int),
    "LLM_NUM_CTX": ("llm_num_ctx", int),
    "LLM_THINK": ("llm_think", _bool),
    "LLM_STRUCTURED": ("llm_structured", str),
    "LLM_CLOUD_PROVIDER": ("llm_cloud_provider", str),
    "LLM_CLOUD_MODEL": ("llm_cloud_model", str),
    "ANTHROPIC_API_KEY": ("llm_cloud_api_key", str),
    "LLM_CLOUD_MAX_OUTPUT_TOKENS": ("llm_cloud_max_output_tokens", int),
    "LLM_CLOUD_EFFORT": ("llm_cloud_effort", str),
    "PROTOTYPE_GENERATOR": ("prototype_generator", str),
    "PROTOTYPE_MAX_ROUNDS": ("prototype_max_rounds", int),
    "HEARTBEAT_SECONDS": ("heartbeat_seconds", float),
    "STALL_TOLERANCE_SECONDS": ("stall_tolerance_seconds", float),
    "GATE2_THRESHOLD": ("gate2_threshold", float),
    "MIN_DIVERSITY": ("min_diversity", float),
    "REPAIR_ROUNDS": ("repair_rounds", int),
    "PDF_FONT_PATH": ("pdf_font_path", str),
    "PDF_BOLD_FONT_PATH": ("pdf_bold_font_path", str),
    "DM_USER_NAME": ("user_name", str),
    "DM_REVIEWER_NAME": ("reviewer_name", str),
}


def load_settings(env_file: Path | None = None, overrides: dict | None = None) -> Settings:
    s = Settings()
    values: dict[str, str] = {}
    env_path = env_file or (PROJECT_ROOT / ".env")
    if env_path.exists():
        values.update({k: v for k, v in dotenv_values(env_path).items() if v is not None})
    values.update({k: v for k, v in os.environ.items() if k in ENV_MAP})
    for key, (attr, conv) in ENV_MAP.items():
        if key in values and values[key] != "":
            setattr(s, attr, conv(values[key]))
    for k, v in (overrides or {}).items():
        setattr(s, k, v)
    return s
