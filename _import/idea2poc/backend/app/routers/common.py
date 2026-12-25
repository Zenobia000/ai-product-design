"""三個 router 共用：錯誤格式、回放模式、專案檢查。"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import HTTPException

from .. import db
from ..testing.schemas import ErrorBody

CODES = {
    "project_not_found": (404, "找不到這個專案"),
    "not_found": (404, "找不到這筆資料"),
    "external_not_allowed": (409, "要先確認內容可以送往外部模型，才能繼續"),
    "length_required": (411, "上傳時要附內容長度"),
    "upload_too_large": (413, "檔案太大"),
    "upload_bad_format": (422, "只能上傳 .html 或 .zip，而且檔案內容要完整"),
    "upload_no_entry_html": (422, "找不到首頁 HTML"),
    "upload_unsafe_path": (422, "壓縮檔裡有不安全的路徑"),
    "upload_too_many_files": (422, "壓縮檔裡的檔案太多，或解開後太大"),
    "upload_busy": (503, "正在處理其他上傳，請稍後再試"),
    "storage_full": (507, "這台電腦的磁碟空間不足，請先清出空間"),
    "wrong_mode": (409, "這個專案的類型不支援這個動作"),
    "project_closed": (409, "專案已結案，請先重新打開"),
    "project_not_closed": (409, "專案還沒結案，不需要重新打開"),
    "reopen_unavailable": (409, "這個專案沒有流程紀錄，不能重新打開；仍可查看與下載"),
    "reopen_failed": (409, "重新打開沒有完成，專案仍是已結案，可以再試一次"),
    "version_conflict": (409, "內容已經有新版本，請重新載入再改"),
    "personas_not_confirmed": (409, "請先確認人設"),
    "personas_stale": (409, "人設依據的決定已經改變，請再確認一次"),
    "plan_not_confirmed": (409, "請先確認測試計畫"),
    "login_not_supported": (409, "這個版本要登入才能操作，目前不能測試。請改用不需要登入的頁面或版本"),
    "plan_stale": (409, "測試計畫依據的內容已經改變，請再確認一次"),
    "prototype_not_ready": (409, "原型還沒準備好，不能開始內測"),
    "tester_unavailable": (503, "內測執行器沒有啟動，請先啟動它再試一次"),
    "upload_preview_missing": (409, "上傳的檔案目前還不能開啟來測試"),
    "run_active": (409, "已經有一輪內測在執行"),
    "run_paused": (409, "這個專案有一輪暫停中，請先繼續或停止它"),
    "run_not_paused": (409, "這一輪沒有暫停"),
    "run_not_finished": (409, "這一輪還沒結束"),
    "budget_exceeded": (409, "這個專案的花費已到上限，請先調高上限再修改"),
    "budget_too_low": (409, "新的上限必須高於已經花掉的金額"),
    "no_issues": (409, "這一輪沒有找到問題，不需要改版"),
    "issues_not_ready": (409, "這一輪的問題還沒整理好，請先重新整理問題，再產生方案"),
    "not_editable": (409, "這份檔案不能自動改，請換一份新檔"),
    "base_version_unavailable": (409, "不能從這個版本出發，請改選其他版本"),
    "revision_running": (409, "改版還在進行，完成後再試"),
    "trial_not_waiting": (409, "原型目前不在等你確認的狀態，請重新整理頁面"),
    "import_disabled": (403, "匯入功能沒有開啟，目前只能載入隨附的示範專案"),
    "project_unreadable": (500, "這個專案的資料有問題，無法顯示。其他專案不受影響，請回專案清單改開別的專案"),
    "replay_mode": (403, "回放模式不能修改專案"),
    "checkpoint_not_found": (404, "找不到這個決定"),
    "checkpoint_not_waiting": (409, "目前不是停在這一步"),
    "budget_exceeded": (409, "花費到上限，調高後才能繼續"),
    "feedback_required": (422, "寫下要怎麼改"),
    "note_too_long": (422, "說明太長"),
}


def fail(code: str, message: Optional[str] = None, **extra: Any) -> HTTPException:
    status, default = CODES[code]
    return HTTPException(status, detail={"code": code, "message": message or default, **extra})


def errors(*codes: str) -> dict[int | str, dict[str, Any]]:
    """OpenAPI 的 responses：把會回的錯誤碼列在說明裡。"""
    out: dict[int | str, dict[str, Any]] = {}
    for code in codes:
        status = CODES[code][0]
        text = out.get(status, {}).get("description")
        out[status] = {"model": ErrorBody, "description": f"{text}、{code}" if text else code}
    return out


READ = errors("project_not_found")
WRITE = ("project_not_found", "replay_mode", "project_closed")


def need(pid: str) -> dict:
    p = db.get_project(pid)
    if not p:
        raise fail("project_not_found")
    return p


def require_live() -> None:
    from .. import main           # 晚一點才匯入：main 會匯入這些 router
    main._require_live()


def need_write(pid: str) -> dict:
    require_live()
    return need(pid)
