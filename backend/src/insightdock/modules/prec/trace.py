"""操作紀錄的來源與範圍守門（FR-PREC-06）。

PREC-1（ADR-007 demo 簡化）：不實際開瀏覽器，操作紀錄來自種子檔（`TraceProvider` 的種子實作）。
實際用 Playwright 操作原型排在 PREC-2；屆時換一個 `TraceProvider` 實作，其餘不動。

範圍守門（`in_scope`）：授權範圍＝原型版本的 `allowed_domains`。絕對網址看網域，相對路徑
視為原型自己的網域。範圍外的步驟一律記成 `blocked_out_of_scope`，不管來源紀錄寫了什麼，
所以「對範圍外目標的連線成功次數為 0，被擋的有紀錄」不靠種子檔的誠實。
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

from insightdock.core.contracts import PrototypeVersion, StepResult, TraceStep

DEFAULT_SEED = (
    Path(__file__).resolve().parents[4] / "seed" / "one_to_hundred" / "prec-trace.json"
)


def host_of(location: str, prototype_url: str) -> str:
    """步驟位置的網域；相對路徑用原型自己的網域。"""
    parsed = urlparse(location)
    if parsed.scheme and parsed.netloc:
        return parsed.netloc.lower()
    return urlparse(prototype_url).netloc.lower()


def in_scope(location: str, prototype_url: str, allowed_domains: Sequence[str]) -> bool:
    host = host_of(location, prototype_url).split(":")[0]
    allowed = {d.lower().strip() for d in allowed_domains if d.strip()}
    return bool(host) and host in allowed


def guard(
    steps: Sequence[TraceStep], prototype_url: str, allowed_domains: Sequence[str]
) -> list[TraceStep]:
    """範圍外的步驟一律改記成被擋（保留原本的位置與動作，方便稽核）；範圍內的原樣。"""
    guarded = []
    for s in steps:
        if in_scope(s.location, prototype_url, allowed_domains):
            guarded.append(s)
        else:
            guarded.append(s.model_copy(update={"result": StepResult.blocked_out_of_scope}))
    return guarded


class TraceProvider(Protocol):
    def load(self, prototype: PrototypeVersion) -> list[TraceStep]:
        """這個原型版本的操作紀錄（未經範圍守門）。"""
        ...


class SeedTraceProvider:
    """從種子檔讀操作紀錄（demo：不開瀏覽器）。所有原型版本共用同一份。"""

    def __init__(self, path: Path = DEFAULT_SEED) -> None:
        self._path = path

    def load(self, prototype: PrototypeVersion) -> list[TraceStep]:
        data = json.loads(self._path.read_text(encoding="utf-8"))
        return [TraceStep.model_validate(s) for s in data["trace"]]
