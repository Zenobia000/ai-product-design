"""Progress lines shown to the user carry no file names, error class names or tool words; the original only goes to the server log."""
import pytest

from backend.app import plain_progress


@pytest.mark.parametrize("raw, said", [
    ("功能巡檢沒有完成，這一輪不列巡檢結果：TimeoutError: page.goto", "功能巡檢沒有完成，這一輪不列巡檢結果"),
    ("有一批資料分析失敗，已略過：JSONDecodeError: Expecting value", "有一批資料分析失敗，已略過"),
    ("AC-3 驗收計畫的網址少了 #（POC 用 hash 路由），程式補上：/budget", "AC-3 的操作步驟已自動補正"),
    ("AC-2 條件要用說的（「午餐」），改用模擬語音入口送出，不點麥克風等辨識；每句由 AI 理解（/api/poc/fill）", "AC-2 用模擬的語音輸入來操作"),
    ("3 條的畫面與上一輪完全相同，沿用上一輪判讀（省下 3 次 VLM 呼叫）", "3 條的畫面與上一輪完全相同，沿用上一輪判讀（省下 3 次 AI 呼叫）"),
    ("改用備援模型（CopyGuardError: src/generated/pages/Page1.jsx）", "改用備援模型"),
    ("src/generated/App.jsx LLM failed", plain_progress.FALLBACK),
])
def test_internal_wording_is_replaced_and_only_logged(raw, said, caplog):
    assert plain_progress.plain(raw) == said
    assert plain_progress.event("research", "t", raw) == {"agent": "research", "task": "t", "message": said}      # nothing else reaches the browser
    assert raw in caplog.text


@pytest.mark.parametrize("line", ["開始蒐集資料：PTT、Dcard／網路、App Store、競品搜尋", "驗收 2/5：AC-2 通過", "模型限速，等待 20 秒後重試（第 1 次）"])
def test_a_plain_line_is_left_alone(line):
    assert plain_progress.event("a", "t", line) == {"agent": "a", "task": "t", "message": line}
