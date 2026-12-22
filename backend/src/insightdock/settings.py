"""讀環境變數與 configs/（連線字串走環境變數，秘密不進版控）。"""

from __future__ import annotations

import os
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]


def configs_dir() -> Path:
    return Path(os.environ.get("INSIGHTDOCK_CONFIGS", REPO_ROOT / "configs"))


def load_routing() -> dict[str, str]:
    data = yaml.safe_load((configs_dir() / "model-routing.yaml").read_text(encoding="utf-8"))
    return dict(data["routes"])


def load_model_config() -> dict:
    """模型客戶端設定：`client: fake`（預設，替身）或 `litellm`（Ollama）。

    環境變數覆寫：INSIGHTDOCK_MODEL_CLIENT、OLLAMA_BASE_URL（compose 用 host.docker.internal 連本機 Ollama）。
    """
    data = yaml.safe_load((configs_dir() / "model-routing.yaml").read_text(encoding="utf-8"))
    cfg = dict(data.get("model") or {})
    cfg["client"] = os.environ.get("INSIGHTDOCK_MODEL_CLIENT") or cfg.get("client", "fake")
    cfg["api_base"] = os.environ.get("OLLAMA_BASE_URL") or cfg.get("api_base")
    return cfg


def load_budget_limit() -> float | None:
    """每案模型用量上限。數值未定（Q-005，不編造）：設定檔沒寫就不設上限。"""
    data = yaml.safe_load((configs_dir() / "model-routing.yaml").read_text(encoding="utf-8"))
    limit = (data.get("budget") or {}).get("per_project_cost")
    return float(limit) if limit is not None else None


def load_demo_accounts() -> list[dict]:
    """demo 帳號（切換帳號示範，不做登入畫面）。"""
    path = configs_dir() / "demo-accounts.yaml"
    return list(yaml.safe_load(path.read_text(encoding="utf-8"))["accounts"])


def load_demo_projects() -> list[dict]:
    """種子專案定義（名稱、路徑、種子目錄）。"""
    path = configs_dir() / "demo-accounts.yaml"
    return list(yaml.safe_load(path.read_text(encoding="utf-8")).get("projects", []))


def seed_dir() -> Path:
    return Path(os.environ.get("INSIGHTDOCK_SEED", REPO_ROOT / "backend" / "seed"))


def stall_after_seconds() -> int:
    """RUNNING 超過多久沒更新、又沒有對應 job，就視為卡住（暫定 300 秒＝5 分鐘，待確認）。"""
    return int(os.environ.get("INSIGHTDOCK_STALL_SECONDS", "300"))


def database_url() -> str | None:
    """有設定就用 PostgreSQL，沒有就用記憶體（單元測試與無 Docker 的本機開發）。"""
    return os.environ.get("DATABASE_URL") or None
