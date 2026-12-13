"""API 規格固定：docs/openapi.json 必須和程式一致。

失敗時代表有人改了 API 格式。確認是刻意的變動後，執行
    python course_utils/export_openapi.py
再把 docs/openapi.json 一起提交，並通知前端。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "course_utils"))

import export_openapi  # noqa: E402

# 前端依賴的路徑：拿掉或改名都要先和前端討論
EXPECTED_PATHS = {
    "/health",
    "/api/interviews",
    "/api/interviews/{interview_id}",
    "/api/interviews/{interview_id}/recording",
    "/api/jobs/{job_id}",
    "/api/interviews/{interview_id}/transcript",
    "/api/interviews/{interview_id}/findings",
    "/api/findings/{finding_id}",
    "/api/interviews/{interview_id}/report",
    "/api/interviews/{interview_id}/coverage-check",
    "/api/redact",
    "/api/admin/retention/run",
    # 三模型（0.2.0）
    "/api/model-sessions",
    "/api/model-sessions/{session_id}",
    "/api/model-sessions/{session_id}/turns",
    "/api/model-sessions/{session_id}/close",
    "/api/interviews/{interview_id}/report-drafts",
    "/api/report-drafts/{report_id}",
    "/api/research-runs",
    "/api/research-runs/{run_id}",
    "/api/research-runs/{run_id}/questionnaire",
    "/api/research-runs/{run_id}/roadmap-decision",
    "/api/research-runs/{run_id}/usability-test",
    "/api/research-runs/{run_id}/plan-selection",
    "/api/research-runs/{run_id}/adoption-decision",
    "/api/research-runs/{run_id}/outcome",
    "/api/research-runs/{run_id}/retry",
    "/api/research-runs/{run_id}/manual-result",
    "/api/research-runs/{run_id}/budget",
}


def test_openapi_file_is_up_to_date():
    assert export_openapi.is_up_to_date(), "docs/openapi.json 已過期，請執行 python course_utils/export_openapi.py"


def test_contract_detects_field_changes():
    """確認比對真的有作用：拿掉一個欄位或選項值時要判定為不一致"""
    spec = export_openapi.current_spec()
    base = export_openapi.contract(spec)
    spec["components"]["schemas"]["Finding"]["properties"].pop("generator")
    assert export_openapi.contract(spec) != base
    spec = export_openapi.current_spec()
    spec["components"]["schemas"]["ReviewAction"]["properties"]["action"]["enum"] = ["accept"]
    assert export_openapi.contract(spec) != base


def test_public_paths_unchanged():
    from app.main import app
    assert set(app.openapi()["paths"]) == EXPECTED_PATHS
