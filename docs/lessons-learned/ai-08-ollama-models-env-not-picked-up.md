# ai-08：Ollama 伺服器沒讀到 OLLAMA_MODELS，模型差點放到 C 槽

> 類別：AI｜記錄者：AI科學家｜發生於：T45；`docs/demo/runbook.md` §1、§8｜日期：2026-12-21

## 症狀

已設好使用者環境變數 `OLLAMA_MODELS=D:\ollama\models`，但 `server.log` 的 server config 顯示 `OLLAMA_MODELS:C:\Users\<user>\.ollama\models`。

## 根因

安裝程式結束時自動啟動了 Ollama App 與伺服器，它們繼承的是**安裝當下**的環境，沒有新設的變數。從工具的子行程再開 App，伺服器也沒有起來（`ollama server not ready`）。

## 怎麼修

結束所有 `ollama` 行程，在已設 `$env:OLLAMA_MODELS` 的 PowerShell 中用 `Start-Process ollama.exe serve -WindowStyle Hidden` 手動啟動，日誌導到 `D:\ollama\logs`。下載前先確認日誌裡的 `OLLAMA_MODELS` 是 D 槽。

## 學到什麼

「設了環境變數」不等於「行程讀到了」；一定要從伺服器自己的日誌確認。下載大檔前先確認路徑，避免塞爆 C 槽。

## 給 AI 的處理步驟

1. 讀 `%LOCALAPPDATA%\Ollama\server.log`（或自導的日誌）中最後一筆 `server config` 的 `OLLAMA_MODELS`。
2. 不對就結束 `ollama*` 行程，在已設變數的殼層重新啟動 serve。
3. 確認 `ollama list` 與 D 槽資料夾大小一致後才 `pull`。
4. 重開機後再確認一次（App 自動啟動時是否讀到變數，尚未驗證）。
