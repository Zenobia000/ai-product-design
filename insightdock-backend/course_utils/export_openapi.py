"""匯出 API 規格（OpenAPI JSON）給前端串接。

    python course_utils/export_openapi.py           # 寫入 docs/openapi.json
    python course_utils/export_openapi.py --check   # 只檢查有沒有過期（CI／提交前用）

改了 schemas.py 或 routers/ 之後要重新匯出並一起提交，
tests/test_openapi.py 會在規格和程式不一致時失敗，提醒大家 API 有變動。

比對時只看「API 合約」：路徑、參數、request／response 用哪個格式、
每個格式有哪些欄位與選項值。不同版本的 FastAPI 產生的細節不同，不影響比對。
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "openapi.json"


def current_spec() -> dict:
    sys.path.insert(0, str(ROOT))
    from app.main import app
    return copy.deepcopy(app.openapi())   # FastAPI 會快取這個物件，回傳複本避免被改到


def render() -> str:
    return json.dumps(current_spec(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def saved_spec() -> dict:
    return json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}


def contract(spec: dict) -> dict:
    """從 OpenAPI 取出前端實際依賴的部分。"""
    ops = {}
    for path, methods in spec.get("paths", {}).items():
        for method, op in methods.items():
            ok = [v for k, v in op.get("responses", {}).items() if k.startswith("2")]
            ops[f"{method.upper()} {path}"] = {
                "params": sorted(f"{p['in']}:{p['name']}" for p in op.get("parameters", [])),
                "body": _refs(op.get("requestBody")),
                "response": _refs(ok),
            }
    schemas = {}
    for name, sch in spec.get("components", {}).get("schemas", {}).items():
        props = sch.get("properties", {})
        schemas[name] = {
            "required": sorted(sch.get("required", [])),
            "fields": {k: {"refs": _refs(v), "enum": sorted(map(str, _enums(v)))} for k, v in props.items()},
        }
    return {"operations": ops, "schemas": schemas}


def _refs(obj) -> list:
    text = json.dumps(obj or {}, sort_keys=True)
    names = sorted(set(re.findall(r"#/components/schemas/([\w.-]+)", text)))
    return (["array"] if '"type": "array"' in text else []) + names


def _enums(obj) -> set:
    found = set()
    if isinstance(obj, dict):
        found.update(obj.get("enum", []))
        if "const" in obj:
            found.add(obj["const"])
        for v in obj.values():
            found |= _enums(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= _enums(v)
    return found


def is_up_to_date() -> bool:
    return contract(saved_spec()) == contract(current_spec())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="只檢查 docs/openapi.json 是否為最新")
    args = parser.parse_args()
    if args.check:
        if not is_up_to_date():
            print("docs/openapi.json 已過期，請執行 python course_utils/export_openapi.py")
            return 1
        print("docs/openapi.json 是最新的")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render(), encoding="utf-8")
    print(f"已寫入 {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
