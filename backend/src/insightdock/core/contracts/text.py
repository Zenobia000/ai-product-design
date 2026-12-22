"""文字與清單欄位「是否為空」的共同定義（只依賴標準庫）。

PLAN 的完整性判定與 TRIA、REDS 的必填檢查都用這一份，不各寫一套。
"""

from __future__ import annotations

from typing import Any


def is_blank(value: Any) -> bool:
    """空＝缺省、None、空字串、僅空白字元，或清單內全部項目皆空白。佔位文字不算空（暫定）。"""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    if isinstance(value, (list, tuple)):
        return all(is_blank(item) for item in value)
    return False
