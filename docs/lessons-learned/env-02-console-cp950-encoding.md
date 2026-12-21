# 主控台是 cp950，印出或讀取中文會報錯

> 日期：2026-12-21｜類別：env｜提供：工程開發1

## 症狀（看到什麼）

Windows 上 `python script.py` 印中文出現 `UnicodeEncodeError`（`cp950`）；`alembic` 讀 `alembic.ini` 出現 `UnicodeDecodeError`；檢查器輸出變亂碼。

## 根因

Windows 繁中環境的預設編碼是 cp950，不是 UTF-8。Python 的 stdout 與預設檔案編碼都跟著走；`alembic.ini` 裡的中文註解被 cp950 解碼失敗。

## 怎麼修

- 執行腳本前設 `PYTHONIOENCODING=utf-8`，或用 `python -X utf8`。
- `alembic.ini` 只放 ASCII 註解（中文說明放別處）。
- 讀寫檔案時明確指定 `encoding="utf-8"`。

## 學到什麼

- 不要假設編碼；跨平台工具的設定檔避免非 ASCII。
- `docs/ai/*-ai-output-spec.md` 的驗證區已有同樣提醒。

## 給 AI 的處理步驟

1. 看到 `UnicodeEncodeError`／`UnicodeDecodeError` 與 cp950：先設 `PYTHONIOENCODING=utf-8` 或加 `-X utf8` 再跑一次。
2. 若是設定檔解碼失敗，把非 ASCII 內容移出該檔。
3. 自己寫的腳本：`open(..., encoding="utf-8")`，不要靠預設。
