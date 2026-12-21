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


def load_demo_accounts() -> list[dict]:
    """demo 帳號（切換帳號示範，不做登入畫面）。"""
    path = configs_dir() / "demo-accounts.yaml"
    return list(yaml.safe_load(path.read_text(encoding="utf-8"))["accounts"])
