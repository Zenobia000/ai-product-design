"""匯入的專案包是別人給的資料：網址與本機路徑不能照單全收。

- preview_url：由專案編號與版本號重組，不用包裡的值
- source_path：同上，只能指到這個專案自己的版本資料夾（驗收會讀這個資料夾並送給模型）
- 其他網址：只留 http、https 與站內路徑，擋掉 javascript: 之類"""
from __future__ import annotations

import json
import re
from typing import Any, Optional

_URL_KEYS = {"url", "urls", "href", "src", "link", "evidence_screenshot"}
_SCHEME = re.compile(r"^([^/?#]*):")


def safe_url(u: str) -> str:
    u2 = re.sub(r"[\x00-\x20\x7f]", "", u)
    m = _SCHEME.match(u2)
    return u if not m or m[1].lower() in ("http", "https") else ""


def version_name(d: dict) -> Optional[str]:
    """這筆原型資料的版本資料夾名稱（v3）。"""
    for key, pat in (("preview_url", r"/(v\d{1,6})/?$"), ("source_path", r"(?:^|[/\\])(v\d{1,6})[/\\]?$")):
        m = re.search(pat, str(d.get(key) or ""))
        if m:
            return m[1]
    v = d.get("poc_version") or d.get("version")
    return f"v{v}" if type(v) is int and v > 0 else None


def preview_url(pid: str, d: dict) -> str:
    from . import bundle
    v = version_name(d)
    return f"{bundle.preview_base()}/preview/{pid}/{v}/" if v else ""


def clean(v: Any, pid: str, key: str = "") -> Any:
    from . import bundle
    if isinstance(v, str):
        return safe_url(v) if key in _URL_KEYS or key.endswith("_url") else v
    if type(v) is list:
        return [clean(x, pid, key) for x in v]
    if type(v) is dict:
        out = {k: clean(x, pid, k if isinstance(k, str) else "") for k, x in v.items()}
        if v.get("preview_url"):
            style = re.search(rf"/preview/({re.escape(pid)[:200]}-style-[A-Za-z0-9_-]{{1,40}})/(v\d{{1,6}})/?$", str(v["preview_url"]))
            out["preview_url"] = f"{bundle.preview_base()}/preview/{style[1]}/{style[2]}/" if style else preview_url(pid, v)
        if v.get("source_path"):
            name = version_name(v)
            out["source_path"] = str(bundle.versions_dir() / pid / name) if name else ""
        return out
    return v


def clean_json(raw: Optional[str], pid: str) -> Optional[str]:
    return raw if raw is None else json.dumps(clean(json.loads(raw), pid), ensure_ascii=False)
