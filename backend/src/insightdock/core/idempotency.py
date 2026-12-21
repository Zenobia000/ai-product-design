"""四層冪等鍵的計算（ADR-004 規則 6；CORE 草案 §3.0）。"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable

from .contracts import Ref


def task_key(project_id: str, task_type: str, input_refs: Iterable[Ref]) -> str:
    """任務層：project_id＋task_type＋排序後 input_refs 取雜湊；不含 run_id。"""
    refs = sorted(r.key() for r in input_refs)
    raw = "|".join([project_id, str(task_type), *refs])
    return hashlib.sha256(raw.encode()).hexdigest()


def creation_scope(project_id: str | None, user_id: str, kind: str, client_key: str) -> str:
    """建立層：唯一性＝project_id＋物件種類＋client 鍵。

    create_project 尚無 project_id，作用域改為呼叫者＋鍵（待架構師確認）。
    """
    owner = f"project:{project_id}" if project_id else f"user:{user_id}"
    return f"{owner}|{kind}|{client_key}"


def node_key(run_id: str, node_id: str, round_no: int = 1) -> str:
    """流程節點層：run_id＋節點 ID＋輪次。恢復時重跑的節點靠它不重複產生副作用。"""
    return f"{run_id}|{node_id}|{round_no}"


def payload_hash(content: dict) -> str:
    """同鍵不同內容要能偵測（回 version_conflict）。"""
    return hashlib.sha256(
        json.dumps(content, sort_keys=True, ensure_ascii=False, default=str).encode()
    ).hexdigest()
