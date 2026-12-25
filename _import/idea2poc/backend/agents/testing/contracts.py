"""The 1→100 contract files (JSON Schema, strategy catalog, model steps): the only source of those rules, read, never copied.

Looked up in TESTER_CONTRACTS, then <repo>/contracts/tester, then _import/product_hatcher/contracts (until the folders are merged)."""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

_HERE = Path(__file__).resolve()


def root() -> Path:
    set_ = os.getenv("TESTER_CONTRACTS")
    places = [Path(set_)] if set_ else [p / rel for p in _HERE.parents for rel in ("contracts/tester", "product_hatcher/contracts")]
    for p in places:
        if (p / "schemas" / "common.schema.json").is_file():
            return p
    raise RuntimeError("找不到 1→100 的契約檔；請設定 TESTER_CONTRACTS")


NEEDED = ("catalog/persona-strategy.v1.json", "model-tools/model-steps.v1.json", "model-tools/tools.v1.json",
          *(f"schemas/{n}.schema.json" for n in ("action-event", "analysis", "common", "model-inputs", "model-outputs", "observation", "persona-set", "task-attempt", "task-specification")))


def missing() -> str:
    """What is not there, for the start-up check; "" = every file the steps read."""
    try:
        at = root()
    except RuntimeError as e:
        return str(e)
    named = {f"schemas/{n}" for f in (at / "schemas").glob("*.schema.json") for n in re.findall(r"[\w-]+\.schema\.json", f.read_text("utf-8"))}      # files point at each other
    gone = sorted(f for f in {*NEEDED, *named} if not (at / f).is_file())
    return f"1→100 的契約檔不完整，{at} 缺少：{'、'.join(gone)}" if gone else ""


@lru_cache(maxsize=None)
def load(path: str) -> Any:
    return json.loads((root() / path).read_text("utf-8"))


@lru_cache(maxsize=1)
def _registry() -> Registry:
    files = sorted((root() / "schemas").glob("*.schema.json"))
    return Registry().with_resources((d["$id"], Resource.from_contents(d)) for d in (json.loads(f.read_text("utf-8")) for f in files))


@lru_cache(maxsize=None)
def validator(ref: str) -> Draft202012Validator:
    """ref: "model-inputs.schema.json#/$defs/tasks"."""
    name, _, pointer = ref.partition("#")
    return Draft202012Validator({"$ref": load(f"schemas/{name}")["$id"] + ("#" + pointer if pointer else "")}, registry=_registry())


def errors(ref: str, value: Any, limit: int = 10) -> list[str]:
    """Short messages a model can act on; [] = valid."""
    return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}：{e.message[:200]}" for _, e in zip(range(limit), validator(ref).iter_errors(value))]


def output_schema(name: str) -> dict:
    """A structured-output schema, sent to the model as it is."""
    return load("schemas/model-outputs.schema.json")["$defs"][name]


def catalog() -> dict:
    return load("catalog/persona-strategy.v1.json")
