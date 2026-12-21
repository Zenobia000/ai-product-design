"""demo 專用端點：帳號清單，供前端頁首的帳號選單使用（不做登入畫面）。

資料來自 configs/demo-accounts.yaml。切換帳號＝前端之後的每個請求帶 X-Demo-User 標頭。
這支端點不需要身分（選單要在選帳號之前就能載入），也不洩漏任何專案內容，只有帳號與專案名稱。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter


def build_demo_router(accounts: list[dict[str, Any]]) -> APIRouter:
    router = APIRouter(prefix="/demo")
    listing = [
        {"user_id": a["user_id"], "projects": list(a.get("projects", []))} for a in accounts
    ]

    @router.get("/accounts")
    def list_accounts() -> dict:
        return {"accounts": listing}

    return router
