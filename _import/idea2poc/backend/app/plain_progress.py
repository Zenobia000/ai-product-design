"""進度訊息原本是寫給開發看的（工具名稱、檔名、錯誤名稱、欄位名）；畫面只放白話，原文只寫進後端的 log（事件會送到瀏覽器，不放原文）。

agent_progress 的兩個出口（graph 的 on_progress、usage 的 llm 通知）都經過 event()。認得的句子換成白話；
認不得、又帶內部字串的，只留冒號前面看得懂的那一段，連那一段都不行就只說正在處理。
"""
from __future__ import annotations

import logging
import re

log = logging.getLogger(__name__)

FALLBACK = "正在處理中"
_SAY = tuple((re.compile(p), t) for p, t in (
    (r"^測試模式：.*acceptance_stub", "測試模式：使用指定的驗收結果"),
    (r"^功能巡檢沒有完成", "功能巡檢沒有完成，這一輪不列巡檢結果"),
    (r"^巡檢頁面提醒：", "功能巡檢發現有些頁面需要留意"),
    (r"^巡檢略過", "功能巡檢有些輸入框沒有檢查到"),
    (r"^修正無效：", "有些問題修改後結果仍然一樣"),
    (r"^(AC-\d+) 條件要用說的.*", r"\1 用模擬的語音輸入來操作"),
    (r"^(AC-\d+) 驗收(?:計畫)?.*(?:網址少了|漏了條件裡的點擊).*", r"\1 的操作步驟已自動補正"),
    (r"^(\d+ 條驗收計畫漏了條件裡的動作，重新規劃一次).*", r"\1"),
    (r"^主色與圓角比對：(.*)", r"主色與圓角比對：\1"),
    (r"^(有一批資料分析失敗，已略過|分群輸入沒有存下來|引用核對沒有完成).*", r"\1"),
))
_WORDS = (("VLM", "AI"), ("POC", "原型"), ("DesignSpec", "設計規格"))
_INTERNAL = re.compile(r"[A-Za-z]*(?:Error|Exception)\b|Traceback|\bsrc/|/api/|\.(?:jsx?|tsx?|mjs|py|json|css)\b|\b[a-z]+_[a-z_]+\b|\bLLM\b|"
                       r"\b(?:testid|role)=|\bowner=|\bmock\b|\bstub\b|\bDOM\b|\bselector\b")


def plain(message: str) -> str:
    text = str(message).strip()
    for pattern, say in _SAY:
        m = pattern.search(text)
        if m:
            text = m.expand(say)
            break
    for word, say in _WORDS:
        text = re.sub(rf"(?<![A-Za-z]){word}(?![A-Za-z])", say, text)
    if not _INTERNAL.search(text):
        return text
    head = re.split(r"[：:（(]", text, maxsplit=1)[0].strip()
    return head if head and head != text and not _INTERNAL.search(head) else FALLBACK


def event(agent: str, task: str, message: str) -> dict:
    """agent_progress 的資料（會送到瀏覽器）：只有改寫後的 message；有改寫時原文寫進 log。"""
    said = plain(message)
    if said != str(message):                 # 伺服器以 warning 等級執行，info 不會留下
        log.warning("進度原文（%s／%s）：%s", agent, task, message)
    return {"agent": agent, "task": task, "message": said}
