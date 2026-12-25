"""匯出 OpenAPI，給前端產生型別：python -m backend.app.openapi_export [--check] [-o 路徑]

內容含既有 0→1 端點與新端點，另把新的 SSE 事件放進 components.schemas（OpenAPI 描述不了 SSE 的 data）。
--check：檔案與程式不一致時回傳 1。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pydantic.json_schema import models_json_schema

from .iteration.schemas import EVENTS as ITERATION_EVENTS
from .testing.schemas import EVENTS as TESTING_EVENTS

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "contracts" / "openapi.json"
# 0→1 與內測各有一個 Evidence，FastAPI 會改用帶模組路徑的長名。內測的已有前端在用，保留原名。
NAMES = {"backend__app__testing__schemas__Evidence": "Evidence", "shared__schemas__models__Evidence": "ResearchEvidence"}
EVENTS = {**TESTING_EVENTS, **ITERATION_EVENTS}


def build() -> dict:
    from .main import app
    text = json.dumps(app.openapi())                     # 複製一份，不動到 app 快取的內容
    for long, short in NAMES.items():
        text = text.replace(f'"{long}"', f'"{short}"').replace(f'schemas/{long}"', f'schemas/{short}"')
    doc = json.loads(text)
    schemas = doc["components"]["schemas"]
    _, extra = models_json_schema([(m, "serialization") for m in EVENTS.values()], ref_template="#/components/schemas/{model}")
    for name, schema in extra["$defs"].items():
        schemas.setdefault(name, schema)
    schemas["SseEvents"] = {"title": "SseEvents", "type": "object", "required": list(EVENTS), "description": "SSE 事件名稱 → data 的格式（只列 MVP 新增的事件）",
                            "properties": {k: {"$ref": f"#/components/schemas/{m.__name__}"} for k, m in EVENTS.items()}}
    return doc


def render() -> str:
    return json.dumps(build(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    text = render()
    if a.check:
        same = a.out.is_file() and a.out.read_text(encoding="utf-8") == text
        print("openapi.json 與程式一致" if same else "openapi.json 過期，請重新執行 python -m backend.app.openapi_export")
        return 0 if same else 1
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"已寫入 {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
