"""流程快照（LangGraph checkpoint）的唯一讀寫設定。讀快照一律經過這裡，不要另外建立 SqliteSaver。

套件預設會還原任何型別，等於執行資料裡指定的函式；快照可能來自匯入的專案包，所以只允許內建的安全型別。
我們的狀態只有 dict／list／文字／數字，不需要其他型別。不用環境變數 LANGGRAPH_STRICT_MSGPACK：它在 import 時就讀完了。"""
from __future__ import annotations

import sqlite3

from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver

SERDE = JsonPlusSerializer(allowed_msgpack_modules=None)
TYPES = {"msgpack", "null", "bytes", "bytearray", "empty"}          # 匯入時可接受的格式；json／pickle 我們從來不寫


def saver(c: sqlite3.Connection) -> SqliteSaver:
    return SqliteSaver(c, serde=SERDE)
